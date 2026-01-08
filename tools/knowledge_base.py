#!/usr/bin/env python3
"""
Knowledge Base Builder

Creates a searchable knowledge base from:
- X-Plane Plane Maker documentation
- Trident technical manuals
- ACF property schema
- Research documents

Usage:
    python knowledge_base.py build --sources research/ Trident/
    python knowledge_base.py query "wing semi span property"
"""

import json
import os
import re
import hashlib
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional
from collections import defaultdict


def extract_text_from_markdown(filepath: str) -> str:
    """Extract text content from markdown file."""
    with open(filepath, 'r', errors='ignore') as f:
        return f.read()


def extract_text_from_txt(filepath: str) -> str:
    """Extract text content from text file."""
    with open(filepath, 'r', errors='ignore') as f:
        return f.read()


def extract_text_from_pdf(filepath: str) -> str:
    """Extract text from PDF (if pymupdf available)."""
    try:
        import fitz  # pymupdf
        text_parts = []
        with fitz.open(filepath) as doc:
            for page in doc:
                text_parts.append(page.get_text())
        return '\n'.join(text_parts)
    except ImportError:
        print(f"Warning: pymupdf not available, skipping PDF: {filepath}")
        return ""
    except Exception as e:
        print(f"Warning: Could not read PDF {filepath}: {e}")
        return ""


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
    """Split text into overlapping chunks."""
    chunks = []
    pos = 0
    while pos < len(text):
        end = min(pos + chunk_size, len(text))
        chunk = text[pos:end]
        if chunk.strip():
            chunks.append(chunk)
        pos += chunk_size - overlap
    return chunks


def extract_key_terms(text: str) -> List[str]:
    """Extract key technical terms from text."""
    terms = set()
    
    # ACF property patterns
    for match in re.finditer(r'_[a-zA-Z_]+/?\d*/?\w*', text):
        terms.add(match.group().lower())
    
    # Technical terms (capitalized words)
    for match in re.finditer(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text):
        if len(match.group()) > 3:
            terms.add(match.group().lower())
    
    # Numeric specs (e.g., "35.0m", "500 kts")
    for match in re.finditer(r'\d+\.?\d*\s*(?:m|ft|kg|lbs|kts|psi|hp|kw)\b', text):
        terms.add(match.group())
    
    return list(terms)[:50]  # Limit to 50 terms


def build_index(sources: List[str], schema_path: Optional[str] = None) -> Dict[str, Any]:
    """Build knowledge base index from sources."""
    
    kb = {
        'metadata': {
            'sources': sources,
            'document_count': 0,
            'chunk_count': 0
        },
        'documents': [],
        'schema_terms': {},
        'term_index': defaultdict(list)  # term -> [doc_ids]
    }
    
    doc_id = 0
    
    # Index schema if provided
    if schema_path and os.path.exists(schema_path):
        print(f"Indexing schema: {schema_path}")
        with open(schema_path) as f:
            schema = json.load(f)
        
        for prop_template, entry in schema.get('schema', {}).items():
            kb['schema_terms'][prop_template] = {
                'type': entry.get('type'),
                'confidence': entry.get('confidence'),
                'sources': entry.get('sources', [])
            }
            
            # Add to term index
            for part in prop_template.split('/'):
                if part and not part.startswith('{'):
                    kb['term_index'][part.lower()].append(f"schema:{prop_template}")
    
    # Index documents
    for source in sources:
        source_path = Path(source)
        
        if source_path.is_file():
            files = [source_path]
        elif source_path.is_dir():
            files = list(source_path.rglob('*'))
        else:
            print(f"Warning: Source not found: {source}")
            continue
        
        for filepath in files:
            if filepath.is_dir():
                continue
            
            ext = filepath.suffix.lower()
            
            if ext == '.md':
                text = extract_text_from_markdown(str(filepath))
            elif ext == '.txt':
                text = extract_text_from_txt(str(filepath))
            elif ext == '.pdf':
                text = extract_text_from_pdf(str(filepath))
            else:
                continue
            
            if not text.strip():
                continue
            
            print(f"Indexing: {filepath.name}")
            
            # Chunk the document
            chunks = chunk_text(text, chunk_size=1500, overlap=200)
            
            for i, chunk in enumerate(chunks):
                terms = extract_key_terms(chunk)
                
                doc_entry = {
                    'id': doc_id,
                    'source': str(filepath),
                    'chunk_index': i,
                    'content': chunk[:500] + "..." if len(chunk) > 500 else chunk,
                    'full_content_hash': hashlib.md5(chunk.encode()).hexdigest(),
                    'terms': terms
                }
                
                kb['documents'].append(doc_entry)
                
                # Build term index
                for term in terms:
                    kb['term_index'][term.lower()].append(doc_id)
                
                doc_id += 1
                kb['metadata']['chunk_count'] += 1
            
            kb['metadata']['document_count'] += 1
    
    # Convert defaultdict to dict for JSON serialization
    kb['term_index'] = dict(kb['term_index'])
    
    return kb


def search_knowledge_base(kb: Dict[str, Any], query: str, top_k: int = 5) -> List[Dict]:
    """Search knowledge base for relevant documents."""
    
    query_terms = query.lower().split()
    scores = defaultdict(float)
    
    for term in query_terms:
        # Check exact match
        if term in kb['term_index']:
            for doc_id in kb['term_index'][term]:
                scores[doc_id] += 1.0
        
        # Check partial match
        for index_term in kb['term_index']:
            if term in index_term or index_term in term:
                for doc_id in kb['term_index'][index_term]:
                    scores[doc_id] += 0.5
    
    # Sort by score
    ranked = sorted(scores.items(), key=lambda x: -x[1])[:top_k]
    
    results = []
    for doc_id, score in ranked:
        if isinstance(doc_id, str) and doc_id.startswith('schema:'):
            # Schema result
            prop = doc_id.replace('schema:', '')
            results.append({
                'type': 'schema',
                'property': prop,
                'details': kb['schema_terms'].get(prop, {}),
                'score': score
            })
        else:
            # Document result
            for doc in kb['documents']:
                if doc['id'] == doc_id:
                    results.append({
                        'type': 'document',
                        'source': doc['source'],
                        'chunk': doc['chunk_index'],
                        'content': doc['content'],
                        'score': score
                    })
                    break
    
    return results


def main():
    parser = argparse.ArgumentParser(description='Knowledge Base Builder')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Build command
    build_parser = subparsers.add_parser('build', help='Build knowledge base')
    build_parser.add_argument('--sources', '-s', nargs='+', required=True, help='Source directories/files')
    build_parser.add_argument('--schema', help='ACF schema JSON file')
    build_parser.add_argument('--output', '-o', default='knowledge_base.json', help='Output file')
    
    # Query command
    query_parser = subparsers.add_parser('query', help='Query knowledge base')
    query_parser.add_argument('query', help='Search query')
    query_parser.add_argument('--kb', '-k', default='knowledge_base.json', help='Knowledge base file')
    query_parser.add_argument('--top', '-t', type=int, default=5, help='Number of results')
    
    args = parser.parse_args()
    
    if args.command == 'build':
        print("=== Building Knowledge Base ===")
        kb = build_index(args.sources, args.schema)
        
        with open(args.output, 'w') as f:
            json.dump(kb, f, indent=2)
        
        print(f"\n=== Knowledge Base Built ===")
        print(f"Documents: {kb['metadata']['document_count']}")
        print(f"Chunks: {kb['metadata']['chunk_count']}")
        print(f"Schema terms: {len(kb['schema_terms'])}")
        print(f"Index terms: {len(kb['term_index'])}")
        print(f"Saved: {args.output}")
    
    elif args.command == 'query':
        print(f"=== Searching: '{args.query}' ===")
        
        with open(args.kb) as f:
            kb = json.load(f)
        
        results = search_knowledge_base(kb, args.query, args.top)
        
        if not results:
            print("No results found.")
        else:
            for i, result in enumerate(results, 1):
                print(f"\n--- Result {i} (score: {result['score']:.2f}) ---")
                if result['type'] == 'schema':
                    print(f"Type: ACF Property")
                    print(f"Property: {result['property']}")
                    print(f"Details: {result['details']}")
                else:
                    print(f"Type: Document")
                    print(f"Source: {result['source']}")
                    print(f"Content: {result['content'][:300]}...")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
