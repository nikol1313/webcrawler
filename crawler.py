from collections import deque
from bs4 import BeautifulSoup
import requests ,random ,time
from urllib.parse import urljoin ,urlparse

class Webcrawler:

    def __init__(self, starting_url, log_file ,max_depth=5,log_size=20):
        self.history = deque()
        self.forward = deque()
        self.crawl = deque([(starting_url, 0)])
        self.visited = set()
        self.log_buffer = deque(maxlen=log_size)
        self.max_depth = max_depth
        self.log_file = log_file
        self.allowed_domain = urlparse(starting_url).netloc

    def log_action(self, action):
        self.log_buffer.append(action)
        self.log_file.write(action + '\n')
            


    def visit_page(self, url):
        self.history.append(url)
        self.forward.clear()
        self.visited.add(url)
        self.log_action(f"Visited page: {url}")

    def go_back(self):
        if len(self.history) > 1:
            popped = self.history.pop()
            self.forward.append(popped)
            self.log_action(f"Back to: {self.history[-1]}")
        else:
            self.log_action("no pages to go back to")
         
    def go_forward(self):
        if self.forward:
            popped = self.forward.pop()
            self.history.append(popped)
            self.log_action(f"forward to: {popped}")
        else:
            self.log_action("No page to go forward to")

    def crawl_next(self):
        if not self.crawl:
            self.log_action("No more pages in crawl queue")
            return
        url, depth = self.crawl.popleft()
        if url in self.visited:
            return
        try:
            time.sleep(random.uniform(1.0, 3.0))
            headers = {'User-Agent': 'Mozilla/5.0 WebCrawlerSim'}
            response = requests.get(url, headers=headers, timeout=5)

            if "text/html" not in response.headers.get("Content-Type", ""):
                return

            soup = BeautifulSoup(response.text, "html.parser")
            self.visit_page(url)
            self.log_action(f"Crawled: {url}, at depth {depth}")
            if depth < self.max_depth:
                for link in soup.find_all('a', href=True):
                    full_url = urljoin(url, link['href'])
                    if full_url.startswith(('http://', 'https://')) and full_url not in self.visited and urlparse(full_url).netloc == self.allowed_domain:
                        self.crawl.append((full_url, depth + 1))
        except Exception as e:
                self.log_action(f"Failed to fetch {url}: {e}")



    def show_logs(self):
        print("Recent logs:")
        for log in self.log_buffer:
            print(log)
    
if __name__ == "__main__":
    start_url = "https://alte.edu.ge/en"
    with open('crawler.log', 'a', encoding='utf-8') as file_inp:
        browser = Webcrawler(start_url , log_file=file_inp)
        browser.crawl_next()
        browser.crawl_next() 
        browser.crawl_next() 
        browser.crawl_next() 
        browser.crawl_next()
        browser.go_back()
        browser.go_back()
        browser.go_forward()
        browser.show_logs()
