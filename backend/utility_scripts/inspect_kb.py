"""Utility script to inspect all documents in the knowledge base."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import lancedb
import pandas as pd
import json

def inspect_knowledge_base():
    """Inspect all documents stored in LanceDB."""

    db_path = "tmp/lancedb"
    table_name = "investment_context"

    print("=" * 80)
    print("KNOWLEDGE BASE INSPECTION")
    print("=" * 80)

    try:
        db = lancedb.connect(db_path)
        print(f"\n✓ Connected to LanceDB at: {db_path}")

        tables = db.table_names()
        print(f"\n📊 Tables in database: {tables}")

        if table_name not in tables:
            print(f"\n❌ Table '{table_name}' not found!")
            return

        tbl = db.open_table(table_name)
        df = tbl.to_pandas()

        print(f"\n📈 Total documents: {len(df)}")
        print(f"\n📋 Schema: {df.columns.tolist()}")

        # Check embeddings
        first_vector = df['vector'].iloc[0]
        all_zeros = all(v == 0.0 for v in first_vector[:100])
        print(f"\n🔢 Embedding status: {'❌ All zeros (invalid)' if all_zeros else '✓ Valid embeddings'}")
        print(f"   Sample vector values: {first_vector[:10]}")

        # Inspect documents
        print(f"\n" + "=" * 80)
        print("DOCUMENT DETAILS")
        print("=" * 80)

        for idx, row in df.iterrows():
            payload_raw = row['payload']

            # Parse payload if it's a string
            if isinstance(payload_raw, str):
                try:
                    payload = json.loads(payload_raw)
                except:
                    payload = {'content': payload_raw}
            else:
                payload = payload_raw

            print(f"\n{'─' * 80}")
            print(f"Document #{idx + 1}")
            print(f"{'─' * 80}")

            # Extract metadata
            name = payload.get('name', 'Unknown')
            meta_data = payload.get('meta_data', {})
            content = payload.get('content', '')

            print(f"\n📄 Name: {name}")
            print(f"\n🏷️  Metadata:")
            for key, value in meta_data.items():
                if key not in ['chunk', 'chunk_size']:
                    print(f"   - {key}: {value}")

            print(f"\n📝 Content Preview (first 500 chars):")
            print(f"   {content[:500]}")

            if len(content) > 500:
                print(f"   ... (truncated, total length: {len(content)} chars)")

            # Try to identify agent outputs
            if 'AgentOutput' in name or 'agent_output' in meta_data.get('tool', ''):
                print(f"\n⭐ AGENT OUTPUT DETECTED")
                # Try to parse and show structured data
                if 'Agent Analysis:' in content:
                    lines = content.split('\n')
                    for line in lines[:20]:
                        if 'Score:' in line or 'Region:' in line or 'Asset:' in line:
                            print(f"   {line}")

        print(f"\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)

        # Count by tool/source
        tools = {}
        for _, row in df.iterrows():
            payload_raw = row['payload']
            if isinstance(payload_raw, str):
                try:
                    payload = json.loads(payload_raw)
                except:
                    payload = {}
            else:
                payload = payload_raw
            tool = payload.get('meta_data', {}).get('tool', 'unknown')
            tools[tool] = tools.get(tool, 0) + 1

        print(f"\n📊 Documents by source:")
        for tool, count in sorted(tools.items()):
            print(f"   - {tool}: {count}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    inspect_knowledge_base()