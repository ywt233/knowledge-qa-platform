"""端到端测试：创建KB → 上传文档 → 移除文档"""
import asyncio, sys
sys.path.insert(0, '.')
import httpx

BASE = "http://localhost:8000/api/v1"

async def test():
    async with httpx.AsyncClient(timeout=30) as c:
        # 1. 登录
        r = await c.post(f"{BASE}/auth/login", json={"username": "admin", "password": "123456"})
        assert r.status_code == 200, f"登录失败: {r.text}"
        token = r.json()["data"]["access_token"]
        h = {"Authorization": f"Bearer {token}"}
        print("1. 登录成功")

        # 2. 创建知识库
        r = await c.post(f"{BASE}/knowledge-bases/", json={"name": "E2E测试"}, headers=h)
        assert r.status_code == 201, f"创建KB失败: {r.text}"
        kb_id = r.json()["data"]["id"]
        kb_coll = r.json()["data"]["collection_name"]
        print(f"2. 创建KB成功 id={kb_id} collection={kb_coll}")

        # 3. 上传文档
        r = await c.post(f"{BASE}/documents/upload",
                         data={"knowledge_base_id": str(kb_id)},
                         files={"file": ("test.txt", b"这是测试文档内容，用于验证检索功能。", "text/plain")},
                         headers=h)
        assert r.status_code == 201, f"上传失败: {r.text}"
        doc_id = r.json()["data"]["id"]
        print(f"3. 上传文档成功 id={doc_id}")

        # 4. 等待解析...
        await asyncio.sleep(3)

        # 5. 查 KB 内文档
        r = await c.get(f"{BASE}/documents/", params={"knowledge_base_id": kb_id}, headers=h)
        items = r.json()["data"]["items"]
        print(f"4. KB内文档数: {len(items)}")
        for d in items:
            print(f"   doc_id={d['id']} name={d['original_name']} status={d['status']}")

        # 6. 移除文档
        r = await c.delete(f"{BASE}/knowledge-bases/{kb_id}/documents/{doc_id}", headers=h)
        print(f"5. 移除API返回: {r.status_code} {r.json()}")
        doc_ids = r.json().get("data", {}).get("doc_ids", [])
        print(f"   服务端返回的doc_ids: {doc_ids}")
        assert doc_id not in doc_ids, f"BUG: 移除后文档{doc_id}仍在列表中!"

        # 7. 再次查 KB 内文档
        r = await c.get(f"{BASE}/documents/", params={"knowledge_base_id": kb_id}, headers=h)
        items2 = r.json()["data"]["items"]
        ids2 = [d['id'] for d in items2]
        print(f"6. 移除后KB内文档数: {len(items2)}, ids={ids2}")
        assert doc_id not in ids2, f"BUG: 列表API仍返回已移除文档{doc_id}!"

        # 8. 清理
        await c.delete(f"{BASE}/documents/{doc_id}", headers=h)
        await c.delete(f"{BASE}/knowledge-bases/{kb_id}", headers=h)
        print("7. 清理完成")
        print("\n全部通过!")

asyncio.run(test())
