import json
import argparse
from random import shuffle
import nltk

nltk.download('punkt')  # Download the necessary data

from nltk.tokenize import word_tokenize

def get_num_words(sents):

  words_list = [word_tokenize(text) for text in sents]
  num_words = [len(words) for words in words_list]
  num_words.sort()
  count = len(num_words)
  average_words = sum(num_words)/count

  median_words = num_words[count//2]
  ninety_percentile = num_words[int(0.9*count)]
  print(f"Average number of words is {average_words}")
  print(f"Median words are {median_words}")
  print(f"90% percent of chunks have less than {ninety_percentile} words.")

  unique_words_list = [set(words) for words in words_list]
  num_words = [len(words) for words in unique_words_list]
  num_words.sort()
  count = len(num_words)
  average_words = sum(num_words)/count
  median_words = num_words[count//2]
  ninety_percentile = num_words[int(0.9*count)]
  print(f"Average number of unique words is {average_words}")
  print(f"Median number of unique words are {median_words}")
  print(f"90% percent of chunks have less than {ninety_percentile} unique words.")



def load_json(filename):
  with open(filename, "r") as f:
    print(filename)
    json_list = json.load(f)

  text_list = [entry["text"] for entry in json_list]
  shuffle(text_list)

  print(f"Total number of documents is {len(text_list)}.")

  return text_list

if __name__ == "__main__":
  parser = argparse.ArgumentParser(description="Process documents with customizable chunk size.")
  parser.add_argument("--file-name", type=str)
  args = parser.parse_args()

  text_list = load_json(args.file_name)
  text_list = text_list[:1000]
  get_num_words(text_list)
