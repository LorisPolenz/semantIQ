import random
from pprint import pprint
from typing import List

from flask import jsonify
from semantiq.validate import validate_user_input
from semantiq.chatgpt import chatgpt

PROMPT_EVALUATE = '''
please list the following words starting from the most relevant to least relevant to the word "{}"

Words to list: {} 

Please output only the words separated by comma, nothing before

'''


def evaluate_with_gpt(puzzle, word):
    group_neg = puzzle['groupNeg']
    group_pos = puzzle['groupPos']

    all_w = group_neg + group_pos
    rg = random.Random(0)
    rg.shuffle(all_w)

    prompt = PROMPT_EVALUATE.format(word, all_w)

    # GPT-6 Luna accepts only its default temperature, so retries vary
    # through its own sampling; seed keeps each retry's cache entry apart.
    for i in range(10):
        response = chatgpt(prompt, seed=i).strip().replace("'", '').replace('"', '')
        res = [r.strip() for r in response.split(',')]
        if sorted(res) == sorted(all_w):
            return res
        print("got invalid words", res, "retrying")
    raise ValueError('GPT failed to return valid words')


def evaluate(puzzle, word):
    word = word.lower()
    if not validate_user_input(word):
        return jsonify({'error': 'Invalid word'})
    group_pos = puzzle['groupPos']

    res = evaluate_with_gpt(puzzle, word)
    score = sum(r in group_pos for r in res[:3])

    return jsonify({'score': score, 'topWords': res[:3]})
