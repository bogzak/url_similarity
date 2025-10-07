import difflib
import csv


class URLMatcher:
    def __init__(self):
        self.url_list1 = []
        self.url_list2 = []
        self.matches = {}

    def load_url_lists(self, url_list1, url_list2):
        self.url_list1 = url_list1
        self.url_list2 = url_list2

    def calculate_similarity(self, url1, url2):
        return difflib.SequenceMatcher(None, url1, url2).ratio()

    def match_urls(self, filename):
        with open(filename, 'a', newline='', encoding='utf-8') as file:
            fieldnames = ['URL 1', 'URL 2']
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()

            for url1 in self.url_list1:
                best_match = None
                best_similarity = 0

                for url2 in self.url_list2:
                    similarity = self.calculate_similarity(url1, url2)
                    if similarity > best_similarity:
                        best_similarity = similarity
                        best_match = url2

                if best_match is not None:
                    self.matches[url1] = best_match
                    print(url1, best_match)
                    writer.writerow({'URL 1': url1.strip(), 'URL 2': best_match.strip()})
