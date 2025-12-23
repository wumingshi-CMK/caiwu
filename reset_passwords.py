from __future__ import annotations
import argparse
import csv
import os
import sys
import time
from typing import List, Dict

import pymysql
from werkzeug.security import generate_password_hash

from config import Config


def get_connection():
    return pymysql.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        db=Config.DB_NAME,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )


def backup_users(conn, backup_path: str) -> int:
    with conn.cursor() as cur:
        cur.execute("SELECT id, username, password, company_id, is_admin, status FROM `user`")
        rows = cur.fetchall()

    if not rows:
        return 0

    os.makedirs(os.path.dirname(backup_path), exist_ok=True)
    with open(backup_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['id', 'username', 'password', 'company_id', 'is_admin', 'status'])
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    return len(rows)


def reset_passwords(conn, new_password: str, user_ids: List[int]) -> int:
    hashed = generate_password_hash(new_password)
    updated = 0
    with conn.cursor() as cur:
        for uid in user_ids:
            cur.execute("UPDATE `user` SET `password` = %s WHERE id = %s", (hashed, uid))
            updated += cur.rowcount
    return updated


def fetch_user_ids(conn) -> List[int]:
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM `user`")
        rows = cur.fetchall()
    return [r['id'] for r in rows]


def main():
    parser = argparse.ArgumentParser(description="Reset all user passwords (default=123456).")
    parser.add_argument("--password", "-p", default="123456", help="New password to set for all users (default: 123456)")
    parser.add_argument("--yes", "-y", action="store_true", help="Skip confirmation and apply changes immediately")
    parser.add_argument("--dry-run", action="store_true", help="Don't modify DB, only show what would be done")
    parser.add_argument("--backup", default=None, help="Backup CSV path (default: database/user_backup_<ts>.csv)")
    args = parser.parse_args()

    backup_path = args.backup or os.path.join("database", f"user_backup_{int(time.time())}.csv")

    try:
        conn = get_connection()
    except Exception as e:
        print(f"[错误] 无法连接数据库：{e}", file=sys.stderr)
        sys.exit(2)

    try:
        user_ids = fetch_user_ids(conn)
        if not user_ids:
            print("未找到任何用户，退出。")
            return

        print(f"将重置的用户数: {len(user_ids)}")
        print(f"备份路径: {backup_path}")
        if args.dry_run:
            print("dry-run 模式：不会修改数据库。")
            conn.close()
            return

        if not args.yes:
            confirm = input(f"确认将 {len(user_ids)} 个用户的密码重置为 '{args.password}' ? (yes/no): ").strip().lower()
            if confirm not in ('y', 'yes'):
                print("已取消。")
                conn.close()
                return

        # 备份
        try:
            count = backup_users(conn, backup_path)
            print(f"已备份 {count} 条用户记录到 {backup_path}")
        except Exception as e:
            print(f"[警告] 备份失败：{e}", file=sys.stderr)

        # 开始事务更新
        try:
            updated = reset_passwords(conn, args.password, user_ids)
            conn.commit()
            print(f"已更新 {updated} 条用户密码。")
            print("操作完成。建议立即测试登录并在确认无误后删除备份或保管好备份文件。")
        except Exception as e:
            conn.rollback()
            print(f"[错误] 更新密码失败，已回滚：{e}", file=sys.stderr)
            sys.exit(3)

    finally:
        try:
            conn.close()
        except:
            pass


if __name__ == "__main__":
    main()


