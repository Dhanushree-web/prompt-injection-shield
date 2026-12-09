"""Quarantine and scan-state management."""
from dataclasses import asdict
from modules.database import Database


class QuarantineManager:
    def __init__(self, db: Database):
        self.db = db

    def store_scan(self, filename, page_count, chunk_count, chunks, detections):
        quarantined = sum(d.classification in ("Suspicious", "Malicious") for d in detections)
        scan_id = self.db.create_scan(filename, page_count, chunk_count, quarantined)
        for chunk, detection in zip(chunks, detections):
            self.db.add_chunk(
                scan_id,
                chunk.id,
                chunk.page_number,
                chunk.text,
                detection.category,
                detection.risk_score,
                detection.classification,
                "; ".join(detection.reasons),
                detection.matched_rule,
                detection.confidence,
            )
        return scan_id

    def safe_chunks(self, chunks, detections):
        return [
            chunk for chunk, detection in zip(chunks, detections)
            if detection.classification == "Safe"
        ]

    def quarantined_chunks(self, scan_id):
        rows = self.db.get_chunks(scan_id)
        return [row for row in rows if row["classification"] in ("Suspicious", "Malicious")]
