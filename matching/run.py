from url_matcher import URLMatcher
import chardet


def get_encoding(file_path):
    with open(file_path, 'rb') as f:
        return chardet.detect(f.read())['encoding']


def read_file(file):
    file_encoding = get_encoding(file)
    links = []
    with open(file, 'r', encoding=file_encoding) as f:
        for link in f:
            links.append(link)
        return links


if __name__ == '__main__':
    url_list1 = read_file(r'/files/404_urls.txt')
    url_list2 = read_file(r'/files/200_urls.txt')

    matcher = URLMatcher()
    matcher.load_url_lists(url_list1, url_list2)
    matcher.match_urls('files/url_matches.csv')
