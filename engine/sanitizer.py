import fitz
import re
from .smart_keywords import arabic_words, all_keywords

class PDFSanitizer:
    def __init__(self, file_stream, access_key=None):
        self.doc = None
        self.has_text = False
        try:
            self.doc = fitz.open(stream=file_stream, filetype="pdf")
        except Exception as e:
            raise ValueError(f"الملف تالف أو غير صالح: {e}")

        if self.doc.is_encrypted:
            if access_key and self.doc.authenticate(access_key):
                pass
            else:
                raise ValueError("الملف مشفر وكلمة المرور غير صحيحة.")

        for page in self.doc:
            if page.get_text().strip():
                self.has_text = True
                break

    def redact_regex(self, pattern, color):
        comp = re.compile(pattern)
        for page in self.doc:
            for w in page.get_text("words"):
                if comp.search(w[4]):
                    rect = fitz.Rect(w[0], w[1], w[2], w[3])
                    page.add_redact_annot(rect, fill=color)

    def smart_redact(self, color, offset=200, wipe_mode="value_only"):
        for page in self.doc:
            for kw in all_keywords:
                rects = page.search_for(kw)
                for rect in rects:
                    pad = max(4, rect.height * 0.15)
                    
                    is_arabic = kw in arabic_words
                    
                    if wipe_mode == "full":
                        target = fitz.Rect(
                            max(0, rect.x0 - offset), rect.y0 - pad,
                            rect.x1 + offset, rect.y1 + pad
                        )
                    else:  # value_only
                        if is_arabic:
                            target = fitz.Rect(
                                max(0, rect.x0 - offset), rect.y0 - pad,
                                rect.x0, rect.y1 + pad
                            )
                        else:
                            target = fitz.Rect(
                                rect.x1, rect.y0 - pad,
                                rect.x1 + offset, rect.y1 + pad
                            )
                    page.add_redact_annot(target, fill=color)

    def redact_numbers(self, color):
        patterns = [
            r"\b[\d٠-٩]{9,16}\b",
            r"\b[\d٠-٩]{1,3}(?:[,،][\d٠-٩]{3})*\b",
            r"\b[\d٠-٩]{2}[/\.-][\d٠-٩]{2}[/\.-][\d٠-٩]{4}\b",
            r"\b[\d٠-٩]{10}\b"
        ]
        for p in patterns:
            self.redact_regex(p, color)

    def custom_redact(self, fields, color):
        for page in self.doc:
            for f in fields:
                rects = page.search_for(f["keyword"])
                for rect in rects:
                    pad = max(4, rect.height * 0.15)
                    offset = f.get("offset", 150)
                    mode = f.get("mode", "offset")
                    direction = f.get("direction", "right")
                    wipe = f.get("wipe", "value_only")

                    if mode == "end":
                        max_x = rect.x1
                        min_x = rect.x0
                        for w2 in page.get_text("words"):
                            if abs(w2[1] - rect.y0) < 5:
                                if w2[2] > max_x: max_x = w2[2]
                                if w2[0] < min_x: min_x = w2[0]
                        if wipe == "full":
                            target = fitz.Rect(min_x - 10, rect.y0 - pad, max_x + 10, rect.y1 + pad)
                        else:
                            if direction == "right":
                                target = fitz.Rect(rect.x1, rect.y0 - pad, max_x + 10, rect.y1 + pad)
                            else:
                                target = fitz.Rect(min_x - 10, rect.y0 - pad, rect.x0, rect.y1 + pad)
                    else:
                        if direction == "right":
                            if wipe == "full":
                                target = fitz.Rect(max(0, rect.x0), rect.y0 - pad, rect.x1 + offset, rect.y1 + pad)
                            else:
                                target = fitz.Rect(rect.x1, rect.y0 - pad, rect.x1 + offset, rect.y1 + pad)
                        else:  # left
                            if wipe == "full":
                                target = fitz.Rect(max(0, rect.x0 - offset), rect.y0 - pad, rect.x1, rect.y1 + pad)
                            else:
                                target = fitz.Rect(max(0, rect.x0 - offset), rect.y0 - pad, rect.x0, rect.y1 + pad)

                    page.add_redact_annot(target, fill=color)

    def redact_exact_phrase(self, phrase, color):
        if not phrase.strip():
            return
        for page in self.doc:
            rects = page.search_for(phrase)
            for rect in rects:
                pad = max(4, rect.height * 0.15)
                target = fitz.Rect(rect.x0, rect.y0 - pad, rect.x1, rect.y1 + pad)
                page.add_redact_annot(target, fill=color)

    def commit(self):
        for page in self.doc:
            page.apply_redactions()
        self.doc.set_metadata({})
        try:
            self.doc.set_xml_metadata(None)
        except:
            pass
        out = self.doc.tobytes()
        self.doc.close()
        return out
