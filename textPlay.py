from datasets import load_dataset

dataset = load_dataset("wikitext", "wikitext-2-raw-v1")
print(dataset)
train_df = dataset["train"].to_pandas()
print(train_df)


# ok here we do a bit of cleaning, append the text into a list, then remove the "" and ' ' from the list.
train_ls = []
for text in train_df["text"]:
    train_ls.append(text)
train_ls

drop_the_string_with= [" ", '']
train_ls = [string for string in train_ls if string not in drop_the_string_with]
print(train_ls[:4])

## lets remove all the = from the text cuz why do we need that 
train_ls = [string.replace("=", "") for string in train_ls]
train_ls = [string.strip() for string in train_ls]
print(train_ls[:4])

## Represent the data in Bits -  Binary representation of text 0-1
text_in_bits = []
for text in train_ls:
    ## awsome so here we are going to encode each word into bits of 8, and then append that to a list.
    bits = ' '.join(format(byte, '08b') for byte in text.encode('utf-8'))
    text_in_bits.append(bits)
print(text_in_bits)
print(len(text_in_bits))

## Represent the data into 256 bytes
### Why 256 ? Binary representation --> 8 bits of 2 possible (0,1) = 2 * 2 * 2 * 2 * 2* 2 * 2 *2 = 256
bytes_list = []
for bits in text_in_bits:
    byte_groups = bits.split()
    bytes_list.extend([int(byte, 2) for byte in byte_groups])
print(bytes_list)
print(len(bytes_list))

## Byte-pair encoding
## awsome now we have the bytes.... 
## now, we are going to create more signals, meaning more unique bytes for each words that appear together
### Ill continue to shrink the sequence of bytes by creating a new byte for each unique sequence of bytes
#### thids is called the byte-pair encoding, and it is a way to create a new byte for each unique sequence of bytes that appear together.

### For example, GPT-4 uses 100,277 symbols
### Byte-Pair encoding (BPE):
#Breaks doown words into smaller, meaning pieces called subwords. it works by repeatedly findingg the most common pairs of characters in the text ad combining them into a new subword until the vocab reaches a desired sized. This helps in handling rare or unknown words by breaking htem into smaller parts that the model has already learend during training. 

from collections import defaultdict
## we will create a function that will learn and return the most frequent pairs from the input
def get_most_frequent_pairs(tokens: list[int]) -> tuple[tuple[int, int], int]:
    pair_freq = defaultdict(int)
    for i in range(len(tokens) - 1):
        pair_freq[tokens[i], tokens[i+1]] += 1
    best_pair = max(pair_freq, key=pair_freq.get)
    return best_pair, pair_freq[best_pair]

get_most_frequent_pairs(bytes_list)

## ok now ill creagte a function that will merge the most frequent pairs into a new symbol (byte)

def merge_pair(tokens: list[int], pair: tuple[int, int]) -> list[int]:
    merged_tokens = []
    new_token = max(tokens) + 1  # create a new token that is not in the current list
    i = 0
    while i < len(tokens):
        if i<len(tokens) -1 and tokens[i] == pair[0] and tokens[i+1] == pair[1]:
            merged_tokens.append(new_token)
            i += 2
        else:
            merged_tokens.append(tokens[i])
            i += 1
    return merged_tokens

merged_tokens = merge_pair(bytes_list, get_most_frequent_pairs(bytes_list)[0])
print(merged_tokens)
print(len(merged_tokens))

# awesome now lets do this iteratively with a loop 
num_merges = 100

for _ in range(num_merges):
    pair, freq = get_most_frequent_pairs(merged_tokens)
    merged_tokens = merge_pair(merged_tokens, pair)
print(merged_tokens)
print(len(merged_tokens))