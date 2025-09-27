"""Clear knowledge base to remove corrupted documents."""
import sys
sys.path.insert(0, '/Users/ssasai/ssa/code/agents/backend')

from src.utils.knowledge_manager import get_knowledge_manager

km = get_knowledge_manager()

print("\n🧹 Clearing knowledge base...")
print(f"URI: {km.uri}")
print(f"Table: {km.table_name}")

stats_before = km.get_stats()
print(f"\nDocuments before: {stats_before.get('estimated_documents', 0)}")

confirm = input("\nAre you sure you want to clear all documents? (yes/no): ")
if confirm.lower() == 'yes':
    km.clear()
    print("\n✅ Knowledge base cleared successfully")

    stats_after = km.get_stats()
    print(f"Documents after: {stats_after.get('estimated_documents', 0)}")
else:
    print("\n❌ Operation cancelled")