from urllib.parse import urlparse, urljoin # parses the url into a URL object, join base url with relative url
from bs4 import BeautifulSoup # for parsing html
import requests

def normalize_url(url):
    parsed_url = urlparse(url) # https://docs.python.org/3/library/urllib.parse.html
    return f"{parsed_url.netloc}{parsed_url.path.rstrip('/')}" # netloc = domain name, path = path of the url with rstrip to remove trailing slash

def get_h1_from_html(html): # https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Your_first_website/Creating_the_content
    soup = BeautifulSoup(html, 'html.parser') # https://www.crummy.com/software/BeautifulSoup/bs4/doc/
    h1_tag = soup.find("h1")
    return h1_tag.get_text(strip=True) if h1_tag else "" # returns h1 if exists, otherwise empty string

def get_first_paragraph_from_html(html): # https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Your_first_website/Creating_the_content
    soup = BeautifulSoup(html, "html.parser")
    main_section = soup.find("main")
    if main_section:
        first_p = main_section.find("p") # prioritize main, find first p in main tag
    else:
        first_p = soup.find("p") # fallback to first p in body if no main tag
    return first_p.get_text(strip=True) if first_p else "" # returns first p if exists, otherwise empty string

def get_urls_from_html(html, base_url):
    urls = []
    soup = BeautifulSoup(html, "html.parser")
    anchors = soup.find_all("a")
    for anchor in anchors: # find all anchor tags in the html, loop through each anchor tag
        if href := anchor.get("href"): # get the href attribute of the anchor tag
            try:
                absolute_url = urljoin(base_url, href) # join the base url with the relative url
                urls.append(absolute_url) # append the joined url to the list
            except Exception as e:
                print(f"{str(e)}: {href}")
    return urls

def get_images_from_html(html, base_url):
    soup = BeautifulSoup(html, 'html.parser')
    images = []
    for img in soup.find_all('img'): # find all image tags in the html, loop through each image tag
        if src := img.get("src"): # get the src attribute of the image tag
            try:
                absolute_url = urljoin(base_url, src) # join the base url with the relative url
                images.append(absolute_url) # append the joined url to the list
            except Exception as e:
                print(f"{str(e)}: {src}")
    return images

def extract_page_data(html, page_url):
    return {
        "url": page_url,
        "h1": get_h1_from_html(html),
        "first_paragraph": get_first_paragraph_from_html(html),
        "outgoing_links": get_urls_from_html(html, page_url),
        "image_urls": get_images_from_html(html, page_url),
    }

def get_html(url):
    try:
        response = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})
    except Exception as e:
        raise Exception(f"network error while fetching {url}: {e}")
    if response.status_code > 399:
        raise Exception(f"got HTTP error: {response.status_code} {response.reason}")
    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type:
        raise Exception(f"got non-HTML response: {content_type}")
    return response.text

def crawl_page(base_url, current_url=None, page_data=None):
    if current_url is None:
        current_url = base_url
    if page_data is None:
        page_data = {}
    urlparsed_current = urlparse(current_url)
    urlparsed_base = urlparse(base_url)
    if urlparsed_current.netloc != urlparsed_base.netloc: # don't crawl external links
        return page_data
    normalized_url = normalize_url(current_url)
    if normalized_url in page_data: # check if already crawled
        print(f"Already crawled: {normalized_url}") # helpful for debugging, can remove if for production
        return page_data
    print(f"Crawling: {current_url}")
    try: # fetch html with error handling
        html = get_html(current_url)
    except Exception as e:
        print(f"Error while crawling {current_url}: {e}")
        return page_data
    data = extract_page_data(html, current_url)
    page_data[normalized_url] = data # extract page data and store in page_data dict
    links = data.get("outgoing_links", []) # get outgoing links from data
    for link in links: 
        crawl_page(base_url, link, page_data) # crawl each link and update page_data dict
    return page_data 

import asyncio
import aiohttp

class AsyncCrawler:
    def __init__(self, base_url, max_concurrency=5, max_pages=100):
        self.base_url = base_url
        self.base_domain = urlparse(base_url).netloc
        self.page_data = {}
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.max_pages = max_pages
        self.should_stop = False # becomes True when limit reached
        self.all_tasks = set() # tracks running tasks
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.session = None

    async def __aenter__(self): # open aiohttp session
        timeout = aiohttp.ClientTimeout(total=30)  # 30 second timeout in case of slow/hanging servers
        self.session = aiohttp.ClientSession(timeout=timeout) # timeout if NR x 30s
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb): # close aiohttp session
        await self.session.close() 

    async def add_page_visit(self, normalized_url): # Check if page visited - boolean (avoid crawling same page multiple times)
        async with self.lock: # lock page_data so only one coroutine can access it at a time
            if self.should_stop: # Check if we should stop
                return False
            if normalized_url in self.page_data: # check if page has already been visited
                return False 
            crawled_count = sum(1 for v in self.page_data.values() if v is not None)
            if crawled_count >= self.max_pages: # Check if we've reached the limit 
                self.should_stop = True
                print(f"Reached maximum number of pages to crawl.")
                for task in self.all_tasks: # Cancel all running tasks
                    task.cancel()
                return False
            self.page_data[normalized_url] = None # if not yet visited, add to dict with value None (placeholder)
            return True # return True (new page)

    async def get_html(self, url): # Fetch HTML asynchronously
        try: # fetch html with error handling
            async with self.session.get(url, headers={"User-Agent": "BootCrawler/1.0"}) as response: # make async http request using aiohttp
                if response.status > 399:
                    raise Exception(f"HTTP error: {response.status}")
                content_type = response.headers.get("content-type", "")
                if "text/html" not in content_type:
                    raise Exception(f"Non-HTML response: {content_type}")
                return await response.text() # get html text, await because async
        except Exception as e:
            raise Exception(f"Error fetching {url}: {e}")

    async def crawl_page(self, current_url): # Crawl a page recursively    
        if self.should_stop: # Check if we should stop
            return
        current_domain = urlparse(current_url).netloc
        if current_domain != self.base_domain: # Check if same domain, prevent crawling external links
            return        
        normalized_url = normalize_url(current_url)
        is_new = await self.add_page_visit(normalized_url) 
        if not is_new: # check if already visited - return if not new
            return
        async with self.semaphore: # Limit concurrent requests with semaphore
            print(f"Crawling: {current_url}")            
            try:
                html = await self.get_html(current_url) # fetch html asynchronously
            except Exception as e:
                print(f"Error: {e}")
                return
            page_info = extract_page_data(html, current_url) # Extract page data
            async with self.lock: # Store page data (with lock for thread safety)
                self.page_data[normalized_url] = page_info
        next_urls = page_info.get("outgoing_links", []) # Get URLs from page
        tasks = [] # Create tasks for each URL
        for next_url in next_urls:
            task = asyncio.create_task(self.crawl_page(next_url))
            tasks.append(task) # add task to list
            self.all_tasks.add(task) # Track the task
        for task in tasks: # loop and await each task
            try:
                await task
            except asyncio.CancelledError: # if task is cancelled, pass
                pass
            finally:
                self.all_tasks.discard(task) # Remove the task from tracking after completion

    async def crawl(self): # Start crawling from base_url
        await self.crawl_page(self.base_url) # start crawling from base_url
        return self.page_data # return all collected page data

async def crawl_site_async(base_url, max_concurrency=5, max_pages=100): # wrapper function to create and use AsyncCrawler
      async with AsyncCrawler(base_url, max_concurrency, max_pages) as crawler: # create crawler with context manager (auto-open/close http session)
          page_data = await crawler.crawl() # start crawling and wait for completion
          return page_data # return all collected page data