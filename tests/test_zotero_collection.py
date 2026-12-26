"""Read-only collection queries against a synthetic Zotero library."""
import importlib.util
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

script = Path(__file__).resolve().parents[1] / "skills/zotero/scripts/query_collection.py"
spec = importlib.util.spec_from_file_location("query_collection", script)
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


class CollectionTests(unittest.TestCase):
    def test_metadata_and_attachments_are_batched_per_collection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = sqlite3.connect(":memory:")
            db.row_factory = sqlite3.Row
            db.executescript("""
                CREATE TABLE fields(fieldID, fieldName);
                INSERT INTO fields VALUES (1, 'title');
                CREATE TABLE collections(collectionID, collectionName);
                INSERT INTO collections VALUES (1, 'Papers'), (2, 'Papers');
                CREATE TABLE collectionItems(collectionID, itemID, orderIndex);
                CREATE TABLE items(itemID INTEGER PRIMARY KEY, key, itemTypeID);
                CREATE TABLE itemTypes(itemTypeID, typeName);
                INSERT INTO itemTypes VALUES (1, 'book'), (2, 'attachment');
                CREATE TABLE itemData(itemID, fieldID, valueID);
                CREATE TABLE itemDataValues(valueID, value);
                INSERT INTO itemData VALUES (2, 1, 5);
                INSERT INTO itemDataValues VALUES (5, 'A title');
                CREATE TABLE itemAttachments(itemID, parentItemID, path, contentType);
                INSERT INTO items VALUES (101, 'PDF', 2);
                INSERT INTO itemAttachments VALUES (101, 2, NULL, 'application/pdf');
                INSERT INTO collectionItems VALUES (2, 2, 1), (1, 101, 0);
            """)
            for i in range(1, 101):
                db.execute("INSERT INTO items VALUES (?, ?, 1)", (i, str(i)))
                db.execute("INSERT INTO collectionItems VALUES (1, ?, ?)", (i, 101 - i))
            trace = []
            db.set_trace_callback(trace.append)
            with patch.object(reader, "open_zotero_db", return_value=(db, None)):
                result = reader.run_backend_sqlite("Papers", root, False)
            items = result["items"]
            self.assertEqual([x["itemID"] for x in items], list(range(100, 0, -1)))
            self.assertEqual(items[-2]["title"], "A title")
            self.assertEqual(items[-2]["collectionID"], 1)
            self.assertEqual(items[-2]["attachments"][0]["attachmentKey"], "PDF")
            self.assertIsNone(items[-2]["attachments"][0]["linkMode"])
            self.assertEqual(items[-1]["title"], "(no title)")
            self.assertEqual(items[-1]["attachments"], [])
            self.assertEqual(len(trace), 9)  # 3 setup reads and 3 per collection
