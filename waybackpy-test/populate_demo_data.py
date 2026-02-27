#!/usr/bin/env python3
"""
Popola il database con dati di esempio per testare il search engine
"""

from search_engine import WaybackSearchEngine
from datetime import datetime

def populate_database():
    """Popola il database con archivi di esempio"""
    
    print("🔧 Popolamento database con dati di esempio...\n")
    
    engine = WaybackSearchEngine()  # Usa wayback_search.db di default
    
    # Archivi di esempio più ricchi
    test_archives = [
        {
            'url': 'https://python.org/docs',
            'archive_url': 'https://web.archive.org/web/20230101/https://python.org/docs',
            'timestamp': '20230101120000',
            'title': 'Python Documentation - Official Tutorial',
            'domain': 'python.org',
            'content': 'Python is a high-level programming language. This comprehensive tutorial covers basics, advanced topics, and best practices for Python development. Learn about data structures, functions, classes, modules, and more.',
            'meta_description': 'Official Python programming tutorial and documentation',
            'meta_keywords': 'python, programming, tutorial, documentation, coding',
            'headers': 'Introduction | Getting Started | Data Types | Functions | Classes | Modules',
            'links': 'Home | Download | Documentation | Community | Success Stories'
        },
        {
            'url': 'https://github.com/python/cpython',
            'archive_url': 'https://web.archive.org/web/20230115/https://github.com/python/cpython',
            'timestamp': '20230115120000',
            'title': 'CPython - Python Implementation on GitHub',
            'domain': 'github.com',
            'content': 'CPython is the reference implementation of Python programming language. Written in C, it is the most widely used Python interpreter. Contribute to the development of Python.',
            'meta_description': 'Python source code repository',
            'meta_keywords': 'python, cpython, source code, github, open source',
            'headers': 'Repository | Code | Issues | Pull Requests | Wiki',
            'links': 'Code | Issues | Pull requests | Actions | Projects'
        },
        {
            'url': 'https://realpython.com/tutorials',
            'archive_url': 'https://web.archive.org/web/20230201/https://realpython.com/tutorials',
            'timestamp': '20230201120000',
            'title': 'Real Python Tutorials - Learn Python Programming',
            'domain': 'realpython.com',
            'content': 'Comprehensive Python tutorials for beginners and advanced developers. Topics include web development with Django and Flask, data science with pandas and numpy, machine learning, automation, and more.',
            'meta_description': 'Python tutorials and courses',
            'meta_keywords': 'python, tutorials, django, flask, data science, machine learning',
            'headers': 'Basics | Web Dev | Data Science | DevOps | Testing',
            'links': 'Tutorials | Courses | Books | Newsletter | Podcast'
        },
        {
            'url': 'https://stackoverflow.com/questions/tagged/python',
            'archive_url': 'https://web.archive.org/web/20230210/https://stackoverflow.com/questions/tagged/python',
            'timestamp': '20230210120000',
            'title': 'Python Questions - Stack Overflow',
            'domain': 'stackoverflow.com',
            'content': 'Questions and answers about Python programming. Get help with Python syntax, libraries, frameworks, debugging, and best practices from the developer community.',
            'meta_description': 'Python Q&A on Stack Overflow',
            'meta_keywords': 'python, questions, answers, help, programming, stackoverflow',
            'headers': 'Questions | Tags | Users | Jobs',
            'links': 'Questions | Tags | Users | Companies | Labs'
        },
        {
            'url': 'https://www.tensorflow.org/tutorials',
            'archive_url': 'https://web.archive.org/web/20230301/https://www.tensorflow.org/tutorials',
            'timestamp': '20230301120000',
            'title': 'TensorFlow Tutorials - Machine Learning Guide',
            'domain': 'tensorflow.org',
            'content': 'Learn machine learning and deep learning with TensorFlow. Tutorials cover neural networks, computer vision, natural language processing, and reinforcement learning. Build AI applications with Python.',
            'meta_description': 'TensorFlow machine learning tutorials',
            'meta_keywords': 'tensorflow, machine learning, deep learning, AI, neural networks, python',
            'headers': 'Basics | Computer Vision | NLP | Reinforcement Learning',
            'links': 'Learn | API | Resources | Community | About'
        },
        {
            'url': 'https://pandas.pydata.org/docs',
            'archive_url': 'https://web.archive.org/web/20230315/https://pandas.pydata.org/docs',
            'timestamp': '20230315120000',
            'title': 'Pandas Documentation - Data Analysis Library',
            'domain': 'pandas.pydata.org',
            'content': 'Pandas is a powerful Python library for data analysis and manipulation. Work with DataFrames, Series, and perform operations like filtering, grouping, merging, and statistical analysis.',
            'meta_description': 'Pandas data analysis documentation',
            'meta_keywords': 'pandas, python, data analysis, dataframe, data science',
            'headers': 'Getting Started | User Guide | API Reference | Development',
            'links': 'Documentation | Community | Donate | About'
        },
        {
            'url': 'https://flask.palletsprojects.com',
            'archive_url': 'https://web.archive.org/web/20230401/https://flask.palletsprojects.com',
            'timestamp': '20230401120000',
            'title': 'Flask Web Framework - Python Microframework',
            'domain': 'flask.palletsprojects.com',
            'content': 'Flask is a lightweight Python web framework. Build web applications quickly with routing, templates, forms, and database integration. Perfect for APIs and small to medium web projects.',
            'meta_description': 'Flask Python web framework',
            'meta_keywords': 'flask, python, web framework, microframework, web development',
            'headers': 'Quickstart | Tutorial | API | Patterns | Extensions',
            'links': 'Documentation | Community | Extensions | Donate'
        },
        {
            'url': 'https://www.djangoproject.com/start',
            'archive_url': 'https://web.archive.org/web/20230415/https://www.djangoproject.com/start',
            'timestamp': '20230415120000',
            'title': 'Django Web Framework - Getting Started',
            'domain': 'djangoproject.com',
            'content': 'Django is a high-level Python web framework for rapid development. Features include ORM, admin interface, authentication, forms, and security. Build scalable web applications with Django.',
            'meta_description': 'Django Python web framework',
            'meta_keywords': 'django, python, web framework, orm, web development',
            'headers': 'Overview | Download | Documentation | Community | Code',
            'links': 'Overview | Download | Documentation | Community | Code'
        },
        {
            'url': 'https://jupyter.org',
            'archive_url': 'https://web.archive.org/web/20230501/https://jupyter.org',
            'timestamp': '20230501120000',
            'title': 'Jupyter Notebook - Interactive Computing',
            'domain': 'jupyter.org',
            'content': 'Jupyter Notebook is an open-source web application for creating and sharing documents with live code, equations, visualizations and narrative text. Popular for data science and machine learning with Python.',
            'meta_description': 'Jupyter interactive computing notebooks',
            'meta_keywords': 'jupyter, notebook, python, data science, interactive computing',
            'headers': 'About | Install | Documentation | Community | Blog',
            'links': 'Try | Install | Documentation | Community | Blog'
        },
        {
            'url': 'https://scikit-learn.org/stable',
            'archive_url': 'https://web.archive.org/web/20230515/https://scikit-learn.org/stable',
            'timestamp': '20230515120000',
            'title': 'Scikit-learn - Machine Learning in Python',
            'domain': 'scikit-learn.org',
            'content': 'Scikit-learn is a machine learning library for Python. Features classification, regression, clustering, dimensionality reduction, model selection, and preprocessing. Built on NumPy, SciPy, and matplotlib.',
            'meta_description': 'Scikit-learn machine learning library',
            'meta_keywords': 'scikit-learn, machine learning, python, classification, regression',
            'headers': 'Getting Started | User Guide | API | Examples | Tutorial',
            'links': 'Install | Documentation | Examples | Support | About'
        }
    ]
    
    # Inserisci archivi
    for i, archive in enumerate(test_archives, 1):
        # Inserisci in archives
        cursor = engine.conn.execute("""
            INSERT INTO archives 
            (url, archive_url, timestamp, title, domain, content_type, 
             status_code, content_hash, indexed_at, last_accessed)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            archive['url'],
            archive['archive_url'],
            archive['timestamp'],
            archive['title'],
            archive['domain'],
            'text/html',
            200,
            f'hash{i}',
            datetime.now().isoformat(),
            datetime.now().isoformat()
        ))
        
        archive_id = cursor.lastrowid
        
        # Inserisci in FTS
        engine.conn.execute("""
            INSERT INTO archives_fts 
            (rowid, url, title, content, meta_description, meta_keywords, headers, links)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            archive_id,
            archive['url'],
            archive['title'],
            archive['content'],
            archive['meta_description'],
            archive['meta_keywords'],
            archive['headers'],
            archive['links']
        ))
        
        print(f"✅ {i:2d}. {archive['title'][:60]}")
    
    engine.conn.commit()
    
    # Mostra statistiche
    stats = engine.get_statistics()
    
    print(f"\n{'='*70}")
    print("📊 STATISTICHE DATABASE")
    print('='*70)
    print(f"\n📚 Archivi totali: {stats['total_archives']}")
    print(f"💾 Dimensione DB: {stats['db_size_mb']:.2f} MB")
    
    if stats['top_domains']:
        print(f"\n🌐 Domini indicizzati:")
        for domain in stats['top_domains']:
            print(f"   • {domain['domain']:30} → {domain['count']:2d} archivi")
    
    # Test ricerche
    print(f"\n{'='*70}")
    print("🔍 TEST RICERCHE")
    print('='*70)
    
    test_queries = [
        ('python', 'Ricerca generica'),
        ('machine learning', 'Ricerca multi-parola'),
        ('"web framework"', 'Frase esatta'),
        ('django OR flask', 'Operatore OR'),
        ('python AND tutorial', 'Operatore AND')
    ]
    
    for query, description in test_queries:
        results = engine.search(query, limit=3)
        print(f"\n{description}: '{query}'")
        print(f"   Trovati {len(results)} risultati")
        for r in results[:2]:
            print(f"   • {r['title'][:55]}")
    
    engine.close()
    
    print(f"\n{'='*70}")
    print("✅ DATABASE POPOLATO CON SUCCESSO!")
    print('='*70)
    print("\n💡 Ora puoi:")
    print("   1. Aprire l'interfaccia web: http://localhost:8502")
    print("   2. Cercare: 'python', 'machine learning', 'web framework', etc.")
    print("   3. Esplorare le statistiche nella tab 'Indicizzazione'")
    print("\n🔍 Buona ricerca!\n")


if __name__ == "__main__":
    populate_database()
