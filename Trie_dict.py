class CompressedArrayTrie:
    def __init__(self):
        self.node_count = 0
        self.end = []
        self.child_index = []
        self.children = []

    def build(self, keywords):
        if not keywords:
            self.node_count = 1
            self.end = [False]
            self.child_index = [(0, 0)]
            self.children = []
            return

        # Step 1: Build a temporary trie structure
        temp_trie = {}
        for word in keywords:
            node = temp_trie
            for char in word:
                if char not in node:
                    node[char] = {}
                node = node[char]
            node['$END$'] = True

        # Step 2: Assign node IDs using DFS to ensure optimal packing
        # DFS guarantees that all children of a node get consecutive IDs
        node_info = []  # List of (node_dict, parent_id, char, is_end)
        id_counter = [0]  # Use list to allow modification in nested function
        
        def dfs(node_dict, parent_id, char):
            current_id = id_counter[0]
            id_counter[0] += 1
            
            is_end = '$END$' in node_dict
            node_info.append((node_dict, parent_id, char, is_end))
            
            # Process children in sorted order for deterministic results
            children = [(c, child_dict) for c, child_dict in node_dict.items() if c != '$END$']
            children.sort()
            
            for child_char, child_dict in children:
                dfs(child_dict, current_id, child_char)
        
        # Start DFS from root
        dfs(temp_trie, -1, None)
        
        self.node_count = len(node_info)
        
        # Step 3: Initialize arrays
        self.end = [False] * self.node_count
        self.child_index = [(0, 0)] * self.node_count
        
        # Step 4: Build the children array with ZERO fragmentation
        # Key insight: Since we used DFS, children of node i will have consecutive IDs
        # We can pack them perfectly without gaps
        
        self.children = []
        children_start_pos = 0
        
        for node_id in range(self.node_count):
            node_dict, parent_id, char, is_end = node_info[node_id]
            
            # Set end marker
            self.end[node_id] = is_end
            
            # Find all children of this node
            children_list = []
            for c, child_dict in node_dict.items():
                if c != '$END$':
                    # Find the node_id of this child
                    child_id = None
                    for i, (child_node_dict, child_parent_id, child_char, _) in enumerate(node_info):
                        if child_node_dict is child_dict and child_parent_id == node_id:
                            child_id = i
                            break
                    
                    if child_id is not None:
                        children_list.append((ord(c), child_id))
            
            # Sort children by character for binary search capability
            children_list.sort()
            
            # Set child_index for this node
            start_pos = len(self.children)
            self.child_index[node_id] = (start_pos, start_pos + len(children_list))
            
            # Add children to the packed array
            self.children.extend(children_list)

    def search_positions(self, text):
        """Find all positions where any keyword starts in the text"""
        if self.node_count == 0:
            return []
            
        positions = []
        n = len(text)
        
        for i in range(n):
            node = 0
            j = i
            
            while j < n and node < self.node_count:
                start, end = self.child_index[node]
                if start == end:  # No children
                    break
                
                found = False
                target_char = ord(text[j])
                
                # Binary search since children are sorted by character
                left, right = start, end - 1
                while left <= right:
                    mid = (left + right) // 2
                    char, child = self.children[mid]
                    
                    if char == target_char:
                        node = child
                        found = True
                        break
                    elif char < target_char:
                        left = mid + 1
                    else:
                        right = mid - 1
                
                if not found:
                    break
                
                j += 1
                
                # Check if we found a complete keyword
                if node < len(self.end) and self.end[node]:
                    positions.append(i)
                    break  # Move to next starting position
        
        return positions

    def search_all_matches(self, text):
        """Find all keyword matches with their positions and lengths"""
        if self.node_count == 0:
            return []
            
        matches = []
        n = len(text)
        
        for i in range(n):
            node = 0
            j = i
            
            while j < n and node < self.node_count:
                start, end = self.child_index[node]
                if start == end:  # No children
                    break
                
                found = False
                target_char = ord(text[j])
                
                # Binary search
                left, right = start, end - 1
                while left <= right:
                    mid = (left + right) // 2
                    char, child = self.children[mid]
                    
                    if char == target_char:
                        node = child
                        found = True
                        break
                    elif char < target_char:
                        left = mid + 1
                    else:
                        right = mid - 1
                
                if not found:
                    break
                
                j += 1
                
                # Check if we found a complete keyword
                if node < len(self.end) and self.end[node]:
                    matches.append((i, j, text[i:j]))  # (start, end, matched_text)
        
        return matches

    def get_all_keywords(self):
        """Reconstruct all keywords from the trie (useful for debugging)"""
        if self.node_count == 0:
            return []
        
        keywords = []
        
        def dfs(node, current_word):
            if node >= len(self.end):
                return
            
            if self.end[node]:
                keywords.append(current_word)
            
            start, end = self.child_index[node]
            for k in range(start, end):
                char, child = self.children[k]
                dfs(child, current_word + chr(char))
        
        dfs(0, "")
        return sorted(keywords)

    def print_detailed_stats(self):
        """Print comprehensive statistics about the trie"""
        print(f"=== Trie Statistics ===")
        print(f"Node count: {self.node_count}")
        print(f"Children array size: {len(self.children)}")
        print(f"Total memory usage: {self.node_count * 2 + len(self.children) * 2} integers")
        
        # Analyze fragmentation (should be ZERO)
        total_children = sum(end - start for start, end in self.child_index)
        print(f"Total children slots: {total_children}")
        print(f"Children array utilization: {len(self.children)}/{total_children} = {len(self.children)/max(1,total_children)*100:.1f}%")
        
        if len(self.children) == total_children:
            print("✓ ZERO FRAGMENTATION ACHIEVED!")
        else:
            print("✗ Fragmentation detected")
        
        # Node distribution
        nodes_with_children = sum(1 for start, end in self.child_index if end > start)
        leaf_nodes = self.node_count - nodes_with_children
        end_nodes = sum(self.end)
        
        print(f"Nodes with children: {nodes_with_children}")
        print(f"Leaf nodes: {leaf_nodes}")
        print(f"End nodes (keywords): {end_nodes}")
        
        if nodes_with_children > 0:
            avg_children = len(self.children) / nodes_with_children
            print(f"Average children per internal node: {avg_children:.2f}")

    def verify_integrity(self, original_keywords):
        """Verify that the trie correctly represents the original keywords"""
        reconstructed = set(self.get_all_keywords())
        original = set(original_keywords)
        
        if reconstructed == original:
            print("✓ Trie integrity verified: all keywords correctly stored")
            return True
        else:
            print("✗ Trie integrity check failed!")
            print(f"Missing: {original - reconstructed}")
            print(f"Extra: {reconstructed - original}")
            return False

    def destroy(self):
        self.node_count = 0
        self.end = []
        self.child_index = []
        self.children = []


