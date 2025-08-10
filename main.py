import datetime
import os
import sqlite3
from typing import List, Optional


class TypechoContent:
    def __init__(self, cid: int, title: str, slug: str, created: int, modified: int,
                 text: str, order: int, authorId: int, template: str, type: str,
                 status: str, password: str, commentsNum: int, allowComment: str,
                 allowPing: str, allowFeed: str, parent: int):
        self.cid = cid
        self.title = title
        self.slug = slug
        self.created = created
        self.modified = modified
        self.text = text
        self.order = order
        self.authorId = authorId
        self.template = template
        self.type = type
        self.status = status
        self.password = password
        self.commentsNum = commentsNum
        self.allowComment = allowComment
        self.allowPing = allowPing
        self.allowFeed = allowFeed
        self.parent = parent

    def __repr__(self):
        return f"TypechoContent(cid={self.cid}, title='{self.title}', slug='{self.slug}')"


class TypechoContentDAO:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def row_to_content(self, row: tuple) -> TypechoContent:
        return TypechoContent(
            cid=row[0],
            title=row[1],
            slug=row[2],
            created=row[3],
            modified=row[4],
            text=row[5],
            order=row[6],
            authorId=row[7],
            template=row[8],
            type=row[9],
            status=row[10],
            password=row[11],
            commentsNum=row[12],
            allowComment=row[13],
            allowPing=row[14],
            allowFeed=row[15],
            parent=row[16]
        )

    def fetch_all_contents(self) -> List[TypechoContent]:
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT cid, title, slug, created, modified, text, `order`, authorId, template, type, status, password, commentsNum, allowComment, allowPing, allowFeed, parent FROM typecho_contents")
        rows = cursor.fetchall()

        conn.close()
        return [self.row_to_content(row) for row in rows]

    def fetch_content_by_id(self, cid: int) -> Optional[TypechoContent]:
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT cid, title, slug, created, modified, text, `order`, authorId, template, type, status, password, commentsNum, allowComment, allowPing, allowFeed, parent 
            FROM typecho_contents 
            WHERE cid = ?
        """, (cid,))

        row = cursor.fetchone()
        conn.close()

        if row:
            return self.row_to_content(row)
        return None

    def fetch_posts_by_author(self, author_id: int) -> List[TypechoContent]:
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT cid, title, slug, created, modified, text, `order`, authorId, template, type, status, password, commentsNum, allowComment, allowPing, allowFeed, parent 
            FROM typecho_contents 
            WHERE authorId = ?
        """, (author_id,))

        rows = cursor.fetchall()
        conn.close()

        return [self.row_to_content(row) for row in rows]

    def fetch_contents_by_type(self, content_type: str) -> List[TypechoContent]:
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT cid, title, slug, created, modified, text, `order`, authorId, template, type, status, password, commentsNum, allowComment, allowPing, allowFeed, parent 
            FROM typecho_contents 
            WHERE type = ?
        """, (content_type,))

        rows = cursor.fetchall()
        conn.close()

        return [self.row_to_content(row) for row in rows]

    def fetch_published_posts(self) -> List[TypechoContent]:
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT cid, title, slug, created, modified, text, `order`, authorId, template, type, status, password, commentsNum, allowComment, allowPing, allowFeed, parent 
            FROM typecho_contents 
            WHERE type = 'post' AND status = 'publish'
            ORDER BY created DESC
        """)

        rows = cursor.fetchall()
        conn.close()

        return [self.row_to_content(row) for row in rows]


if __name__ == '__main__':
    dao = TypechoContentDAO("typecho.db")
    posts = dao.fetch_contents_by_type('post')
    os.makedirs('posts', exist_ok=True)
    for post in posts:
        print(f'cid: {post.cid}')
        print(f'title: {post.title}')
        print(f'slug: {post.slug}')
        print(f'created: {post.created}')
        print(f'modified: {post.modified}')
        print(f'text: {post.text}')
        print(f'order: {post.order}')
        print(f'authorId: {post.authorId}')
        print(f'template: {post.template}')
        print(f'type: {post.type}')
        print(f'status: {post.status}')
        print(f'password: {post.password}')
        print(f'commentsNum: {post.commentsNum}')
        print(f'allowComment: {post.allowComment}')
        print(f'allowPing: {post.allowPing}')
        print(f'allowFeed: {post.allowFeed}')
        print(f'parent: {post.parent}')
        print('-' * 20)
        title_ = post.title.replace('/', '-')
        date_ = datetime.datetime.fromtimestamp(post.created, tz=datetime.timezone.utc).astimezone().isoformat()
        lastmod_ = datetime.datetime.fromtimestamp(post.modified, tz=datetime.timezone.utc).astimezone().isoformat()
        with open(f'posts/{post.cid}-{title_}.md', 'w') as f:
            f.write(
                f'''+++\n'''
                f'''date = '{date_}'\n'''
                f'''lastmod = '{lastmod_}'\n'''
                f'''title = '{title_}'\n'''
                '''+++\n'''
                f'''{post.text}''')

    print(f"\n文章类型内容数量: {len(posts)}")
