from Trie_dict import CompressedArrayTrie

# Comprehensive test suite
def test_zero_fragmentation():
    print("Testing Zero-Fragmentation CompressedArrayTrie\n")
    
    test_cases = [
        {
            'name': 'Simple words',
            'keywords': ['cat', 'car', 'card', 'care', 'careful'],
            'text': 'The cat in the car was very careful with cards'
        },
        {
            'name': 'Prefix chains', 
            'keywords': ['a', 'ab', 'abc', 'abcd', 'abcde'],
            'text': 'abcdef contains multiple prefixes'
        },
        {
            'name': 'Common prefixes',
            'keywords': ['hello', 'help', 'hero', 'her', 'he'],
            'text': 'hello hero, can you help her?'
        },
        {
            'name': 'Single character',
            'keywords': ['a', 'i'],
            'text': 'a quick brown fox jumps, i think'
        },
        {
            'name': 'Empty case',
            'keywords': [],
            'text': 'no keywords to find'
        },
        {
            'name': 'Large case',
            'keywords': [f'word{i}' for i in range(100)] + ['test', 'testing', 'tester'],
            'text': 'word42 and word99 are testing the tester'
        },
        {
            'name': 'No matches',
            'keywords': ['xyz', 'abc'],
            'text': 'no matching words here'
        }
    ]
    
    for case in test_cases:
        print(f"\n{'='*20} {case['name']} {'='*20}")
        
        trie = CompressedArrayTrie()
        trie.build(case['keywords'])
        
        # Print statistics
        trie.print_detailed_stats()
        
        # Verify integrity
        trie.verify_integrity(case['keywords'])
        
        if case['keywords']:  # Skip search for empty case
            # Test search
            positions = trie.search_positions(case['text'])
            matches = trie.search_all_matches(case['text'])
            
            print(f"\nSearch Results:")
            print(f"Text: '{case['text']}'")
            print(f"Match positions: {positions}")
            print(f"All matches: {[(start, end, word) for start, end, word in matches]}")
        
        print()

if __name__ == "__main__":
    test_zero_fragmentation()