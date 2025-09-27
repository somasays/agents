"""Query LanceDB and display detailed document content with metadata."""
import json
import lancedb

# Connect to LanceDB
db = lancedb.connect("tmp/lancedb")

try:
    table = db.open_table("investment_context")
    df = table.to_pandas()

    print(f"\n📊 Total documents in KB: {len(df)}\n")
    print("=" * 100)

    for i, row in df.iterrows():
        # Parse payload JSON
        try:
            payload = json.loads(row['payload'])
            name = payload.get('name', 'Unknown')
            meta = payload.get('meta_data', {})
            content = payload.get('content', '')

            # Extract metadata
            tool = meta.get('tool', 'Unknown')
            query = meta.get('query', 'N/A')[:50]
            timestamp = meta.get('timestamp', 'N/A')[:19]
            region = meta.get('region', 'N/A')
            asset_type = meta.get('asset_type', 'N/A')
            data_source = meta.get('data_source', 'N/A')[:30]
            data_category = meta.get('data_category', 'N/A')
            chunk_size = meta.get('chunk_size', 0)

            # Get content preview - 200 chars
            preview = content[:200].replace('\n', ' ')

            print(f"\n{i+1}. {name}")
            print(f"   Tool: {tool:<20} Category: {data_category:<20}")
            print(f"   Region: {region:<10} Asset: {asset_type:<15}")
            print(f"   Source: {data_source}")
            print(f"   Query: {query}")
            print(f"   Time: {timestamp}")
            print(f"   Content ({chunk_size} chars):")
            print(f"   {preview}...")
            print("-" * 100)

        except Exception as e:
            print(f"{i+1}. Error parsing: {e}")
            print()

except Exception as e:
    print(f"Error opening table: {e}")
    print("\nAvailable tables:", db.table_names())