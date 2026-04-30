import csv

# ======================
# NODE
# ======================
class Node:
    def __init__(self, key, data):
        self.key = key  # Record_ID
        self.data = data
        self.left = None
        self.right = None


# ======================
# BST
# ======================
class BST:
    def __init__(self):
        self.root = None

    # INSERT
    def insert(self, key, data):
        self.root = self._insert(self.root, key, data)

    def _insert(self, node, key, data):
        if node is None:
            return Node(key, data)

        if key < node.key:
            node.left = self._insert(node.left, key, data)
        elif key > node.key:
            node.right = self._insert(node.right, key, data)
        else:
            node.data = data

        return node

    # SEARCH
    def search(self, key):
        return self._search(self.root, key)

    def _search(self, node, key):
        if node is None:
            return None

        if key == node.key:
            return node.data
        elif key < node.key:
            return self._search(node.left, key)
        else:
            return self._search(node.right, key)

    # DELETE
    def delete(self, key):
        self.root = self._delete(self.root, key)

    def _delete(self, node, key):
        if node is None:
            return None

        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            # no child
            if node.left is None and node.right is None:
                return None

            # one child
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left

            # two children
            min_node = self._find_min(node.right)
            node.key = min_node.key
            node.data = min_node.data
            node.right = self._delete(node.right, min_node.key)

        return node

    def _find_min(self, node):
        while node.left:
            node = node.left
        return node

    # INORDER (sorted)
    def inorder(self):
        result = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node, result):
        if node:
            self._inorder(node.left, result)
            result.append(node.key)
            self._inorder(node.right, result)


# ======================
# LOAD CSV
# ======================
def load_csv_to_bst(filename):
    tree = BST()

    with open(filename, newline='') as file:
        reader = csv.DictReader(file)

        for row in reader:
            record_id = int(row["Record_ID"])
            tree.insert(record_id, row)

    return tree


# ======================
# MAIN TEST
# ======================
if __name__ == "__main__":
    filename = "data/autonomous_driving_expanded_dataset.csv"

    tree = load_csv_to_bst(filename)

    print("✅ Data loaded into BST")

    # SEARCH TEST
    test_id = 20260430143522
    result = tree.search(test_id)

    print("\n🔍 Search Result:")
    print(result)

    # DELETE TEST
    tree.delete(test_id)
    print("\n❌ Deleted:", test_id)

    # CHECK AGAIN
    print("\n🔍 Search after delete:")
    print(tree.search(test_id))

    # SORTED OUTPUT
    print("\n📊 First 10 sorted IDs:")
    print(tree.inorder()[:10])
