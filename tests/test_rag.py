#!/usr/bin/env python
"""Test script for RAG system"""

if __name__ == "__main__":
    print("Initializing RAG system...")
    
    try:
        from src.core import build_knowledge_base, search
        
        print("✓ Imports successful")
        print("\nBuilding knowledge base from data/...")
        build_knowledge_base()
        
        print("\n" + "="*60)
        print("Testing search functionality...")
        print("="*60)
        
        test_queries = [
            "fever symptoms",
            "cough and cold",
            "health guidelines"
        ]
        
        for query in test_queries:
            print(f"\nQuery: {query}")
            print("-" * 40)
            result = search(query)
            print(result[:400])
            print()
            
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
