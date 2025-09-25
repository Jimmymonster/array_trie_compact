from Trie_dict import CompressedArrayTrie

trie = CompressedArrayTrie()

trie.build(['ธนาคารกสิกรไทย', 'ธนาคารกรุงไทย', 'ธนาคารกรุงเทพ', 'ธนาคารทหารไทย', 'ธนาคารออมสิน'])
sentence = 'วันนี้ฉันไปฝากเงินที่ธนาคารกสิกรไทยและธนาคารกรุงไทย'

positions = trie.search_positions(sentence)
matcheds = trie.search_all_matches(sentence)

print("Positions:", positions) # start position in sentence of words
print("Matcheds:", matcheds) # [(start position, end position, word)]

trie.destroy() # clear up trie