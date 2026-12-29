#!/usr/bin/env python3
"""
Blog Directory Creator Script

Creates a new directory inside the 'blog' directory with an index.qmd file
containing a Quarto YAML header with the current date.

Usage:
    python create_blog.py <directory_name> [--categories CATEGORY [CATEGORY ...]]
    python create_blog.py "my-new-post"
    python create_blog.py "my new post"        # creates blog/my-new-post
    python create_blog.py "my-new-post" --categories 100DaysOfPolars
    python create_blog.py "my-new-post" --categories 100DaysOfPolars Python DataScience
    python create_blog.py "my-new-post" --duckdb   # {sql} cells run in DuckDB
"""

# import os
import re
import sys
import argparse
from datetime import datetime
from pathlib import Path


def slugify(name):
    """
    Turn a post name into a folder-friendly slug.

    Trims leading/trailing whitespace and replaces each run of spaces
    (or other whitespace) with a single dash, e.g. "new post" -> "new-post".
    """
    return re.sub(r'\s+', '-', name.strip())


def create_blog_post(directory_name, categories=None, duckdb=False):
    """
    Create a new blog post directory with index.qmd file.
    
    Args:
        directory_name (str): Name of the directory to create inside blog/
        categories (list, optional): List of category names for the blog post
        duckdb (bool, optional): Run the post's {sql} cells in DuckDB
    """
    # Get current date in ISO format
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    # Define paths
    blog_dir = Path('blog')
    new_post_dir = blog_dir / directory_name
    index_file = new_post_dir / 'index.qmd'
    
    # Create blog directory if it doesn't exist
    blog_dir.mkdir(exist_ok=True)
    
    # Create the new post directory
    try:
        new_post_dir.mkdir(parents=True, exist_ok=False)
        print(f"Created directory: {new_post_dir}")
    except FileExistsError:
        print(f"Error: Directory '{new_post_dir}' already exists!")
        return False
    
    # Build categories line if categories are provided
    categories_line = ""
    if categories:
        categories_str = ', '.join(categories)
        categories_line = f"categories: [{categories_str}]\n"
    
    jupyter_line = "jupyter: duckdb-sql\n" if duckdb else ""

    # Content for index.qmd file
    qmd_content = f"""---
title: "Title"
subtitle: "Subtitle"
author: '{{{{< var author >}}}}'
date: '{current_date}'
date-format: iso
toc: true
toc-title: 'Sections'
toc-location: right
toc-depth: 3
{categories_line}{jupyter_line}---

"""
    
    # Write the index.qmd file
    try:
        with open(index_file, 'w', encoding='utf-8') as f:
            f.write(qmd_content)
        print(f"Created file: {index_file}")
        print(f"Blog post structure created successfully!")
        return True
    except Exception as e:
        print(f"Error creating index.qmd file: {e}")
        return False


def main():
    """Main function to handle command line arguments and create blog post."""
    parser = argparse.ArgumentParser(
        description='Create a new blog post directory with index.qmd file',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python create_blog.py my-first-post
  python create_blog.py "data-analysis-tutorial" --categories 100DaysOfPolars
  python create_blog.py polars-day-1 --categories 100DaysOfPolars Python DataScience
        """
    )
    
    parser.add_argument(
        'directory_name',
        help='Name of the directory to create inside the blog directory'
    )
    
    parser.add_argument(
        '--categories',
        nargs='+',
        default=None,
        help='Categories for the blog post (optional)'
    )
    
    parser.add_argument(
        '--duckdb',
        action='store_true',
        help="Run the post's {sql} cells in DuckDB and show their results"
    )

    # Parse arguments
    args = parser.parse_args()
    
    # Validate directory name
    directory_name = slugify(args.directory_name)
    if not directory_name:
        print("Error: Directory name cannot be empty!")
        sys.exit(1)
    
    # Check for invalid characters in directory name
    invalid_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
    if any(char in directory_name for char in invalid_chars):
        print(f"Error: Directory name contains invalid characters: {invalid_chars}")
        sys.exit(1)
    
    # Create the blog post
    success = create_blog_post(directory_name, args.categories, args.duckdb)
    
    if success:
        print(f"\nBlog post '{directory_name}' created successfully!")
        if args.categories:
            print(f"Categories: {', '.join(args.categories)}")
        else:
            print("No categories specified")
    else:
        print("\nFailed to create blog post.")
        sys.exit(1)


if __name__ == "__main__":
    main()