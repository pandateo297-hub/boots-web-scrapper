import unittest
from crawl import (
    normalize_url,
    get_h1_from_html,
    get_first_paragraph_from_html,
    get_urls_from_html,
    get_images_from_html,
    extract_page_data
)

class TestCrawl(unittest.TestCase):
    
    # normalize_url tests
    
    def test_normalize_url_protocol(self):
        input_url = "https://blog.boot.dev/path"
        actual = normalize_url(input_url)
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_slash(self):
        input_url = "https://blog.boot.dev/path/"
        actual = normalize_url(input_url)
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_trailing_slash_short(self):
        input_url = "https://blog.boot.dev/"
        actual = normalize_url(input_url)
        expected = "blog.boot.dev"
        self.assertEqual(actual, expected)

    def test_remove_trailing_slash_long_page(self):
        input_url = "https://blog.boot.dev/path/to/page/"
        actual = normalize_url(input_url)
        expected = "blog.boot.dev/path/to/page"
        self.assertEqual(actual, expected)

    def test_normalize_url_capitals(self):
        input_url = "https://BLOG.boot.dev/path"
        actual = normalize_url(input_url)
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_http(self):
        input_url = "http://BLOG.boot.dev/path"
        actual = normalize_url(input_url)
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)
    
    # get_h1_from_html tests

    def test_get_h1_from_html_basic(self):
        input_body = '<html><body><h1>Test Title</h1></body></html>'
        actual = get_h1_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_h1_from_html_no_h1(self):
        input_body = '<html><body><p>No heading here</p></body></html>'
        actual = get_h1_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_h1_from_html_multiple(self):
        input_body = '<html><body><h1>First Title</h1><h1>Second Title</h1></body></html>'
        actual = get_h1_from_html(input_body)
        expected = "First Title"
        self.assertEqual(actual, expected)

    # get_first_paragraph_from_html tests

    def test_get_first_paragraph_from_html_main_priority(self): # if there is a main tag, the first paragraph should be the first paragraph in the main tag
        input_body = '''<html><body>
            <p>Outside paragraph.</p>
            <main>
                <p>Main paragraph.</p>
            </main>
        </body></html>'''
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_no_p(self): # if there is no p tag, the first paragraph should be empty
        input_body = '<html><body><h1>Just a title</h1></body></html>'
        actual = get_first_paragraph_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_no_main(self): # if there is no main tag, the first paragraph should be the first paragraph in the body
        input_body = '<html><body><p>First paragraph.</p><p>Second paragraph.</p></body></html>'
        actual = get_first_paragraph_from_html(input_body)
        expected = "First paragraph."
        self.assertEqual(actual, expected)

    # get_urls_from_html tests

    def test_get_urls_from_html_absolute_url(self):
        input_body = '<a href="https://blog.boot.dev">Boot.dev</a>'
        input_url = "https://blog.boot.dev"
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev"]
        self.assertEqual(actual, expected)
    
    def test_get_urls_from_html_relative_url(self):
        input_body = '<a href="/path/to/page">Link</a>'
        input_url = "https://blog.boot.dev"
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev/path/to/page"]
        self.assertEqual(actual, expected)
    
    def test_get_urls_from_html_multiple(self):
        input_body = '<a href="/page1">Link1</a><a href="/page2">Link2</a>'
        input_url = "https://blog.boot.dev"
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev/page1", "https://blog.boot.dev/page2"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_no_href(self):
        input_body = '<a>Link</a>' # fake link cos no href attribute
        input_url = "https://blog.boot.dev"
        actual = get_urls_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)

    # get_images_from_html tests

    def test_get_images_from_html_absolute_url(self):
        input_body = '<img src="https://blog.boot.dev/logo.png">'
        input_url = "https://blog.boot.dev"
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_relative_url(self):
        input_body = '<img src="/logo.png" alt="Logo">'
        input_url = "https://blog.boot.dev"
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_multiple(self):
        input_body = '<img src="/logo1.png"><img src="/logo2.png">'
        input_url = "https://blog.boot.dev"
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev/logo1.png", "https://blog.boot.dev/logo2.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_no_src(self):
        input_body = '<img alt="Logo">' # fake image cos no src attribute
        input_url = "https://blog.boot.dev"
        actual = get_images_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)
    
    # extract_page_data tests (combination of above tests)

    def test_extract_page_data_basic(self):
        input_body = '''<html><body> 
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>''' # basic html structure with h1, p, a, and img tags
        input_url = "https://blog.boot.dev"
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://blog.boot.dev",
            "h1": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://blog.boot.dev/link1"],
            "image_urls": ["https://blog.boot.dev/image1.jpg"]
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_empty(self):
        input_body = '<html><body></body></html>' # empty html body with no h1/p/a/img tags
        input_url = "https://blog.boot.dev"
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://blog.boot.dev",
            "h1": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": []
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_multiple_links_images(self):
        input_body = '''<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <a href="/link2">Link 2</a>
            <img src="/image1.jpg" alt="Image 1">
            <img src="/image2.jpg" alt="Image 2">
        </body></html>''' # html structure with multiple links and images
        input_url = "https://blog.boot.dev"
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://blog.boot.dev",
            "h1": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://blog.boot.dev/link1", "https://blog.boot.dev/link2"],
            "image_urls": ["https://blog.boot.dev/image1.jpg", "https://blog.boot.dev/image2.jpg"]
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_main_tag_priority(self):
        input_body = '''<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <main>
                <p>This is the main paragraph.</p>
            </main>
        </body></html>''' # html structure with main tag and paragraph in main tag
        input_url = "https://blog.boot.dev"
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://blog.boot.dev",
            "h1": "Test Title",
            "first_paragraph": "This is the main paragraph.", # main tag priority over first paragraph in body
            "outgoing_links": [],
            "image_urls": []
        }
        self.assertEqual(actual, expected)

if __name__ == "__main__":
    unittest.main()