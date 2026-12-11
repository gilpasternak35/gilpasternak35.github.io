#!/usr/bin/env python3
"""Rebuild Gil_Resume.pdf, matching the existing visual format."""

from pathlib import Path

from reportlab.lib.colors import Color, black, HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "information" / "Gil_Resume.pdf"
FONT_DIR = Path("/tmp/lora")
ICON_DIR = Path("/tmp/resume_fonts")

pdfmetrics.registerFont(TTFont("Lora", str(FONT_DIR / "Lora-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Lora-Bold", str(FONT_DIR / "Lora-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Lora-Italic", str(FONT_DIR / "Lora-Italic.ttf")))

PAGE_W, PAGE_H = letter
LEFT = 54
RIGHT = 556
CONTENT_W = RIGHT - LEFT
BODY = 10.1
GRAY_BAR = HexColor("#F5F6F5")
LINE_GAP = 19.2


def wrap_text(c, text, font, size, max_width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else f"{cur} {word}"
        if c.stringWidth(trial, font, size) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines or [""]


class ResumeBuilder:
    def __init__(self):
        self.c = canvas.Canvas(str(OUT), pagesize=letter)
        self.y = PAGE_H - 56
        self.page = 1

    def new_page(self):
        self.c.showPage()
        self.page += 1
        self.y = PAGE_H - 56

    def ensure(self, needed):
        if self.y - needed < 45:
            self.new_page()

    def draw_underline(self, x, y, width, thickness=0.7):
        self.c.setFillColor(black)
        self.c.rect(x, y - 1.2, width, thickness, stroke=0, fill=1)

    def section_heading(self, text):
        self.ensure(36)
        self.y -= 8
        self.c.setFont("Lora-Bold", BODY)
        self.c.setFillColor(black)
        self.c.drawString(LEFT, self.y, text)
        self.draw_underline(LEFT, self.y, self.c.stringWidth(text, "Lora-Bold", BODY))
        self.y -= 22

    def para(self, text, font="Lora", size=BODY, leading=LINE_GAP, first_indent=0):
        lines = wrap_text(self.c, text, font, size, CONTENT_W - first_indent)
        for i, line in enumerate(lines):
            self.ensure(leading)
            self.c.setFont(font, size)
            self.c.setFillColor(black)
            self.c.drawString(LEFT + (first_indent if i == 0 else 0), self.y, line)
            self.y -= leading

    def rich_para(self, segments, size=BODY, leading=LINE_GAP, bullet=False):
        """segments: list of (text, font). Optionally prefixed with a bullet."""
        # Flatten into wrapped lines while preserving bold spans roughly by
        # measuring cumulative width and splitting on spaces.
        tokens = []
        for text, font in segments:
            parts = text.split(" ")
            for i, part in enumerate(parts):
                piece = part if i == len(parts) - 1 else part + " "
                if piece:
                    tokens.append((piece, font))

        x_start = LEFT + (14 if bullet else 0)
        max_w = RIGHT - x_start
        lines = [[]]
        width = 0.0
        for piece, font in tokens:
            w = self.c.stringWidth(piece, font, size)
            if width + w > max_w and lines[-1]:
                lines.append([])
                width = 0.0
            lines[-1].append((piece, font))
            width += w

        for li, line in enumerate(lines):
            self.ensure(leading)
            x = x_start
            if bullet and li == 0:
                self.c.setFont("Lora", size)
                self.c.setFillColor(black)
                self.c.drawString(LEFT, self.y, "•")
            for piece, font in line:
                self.c.setFont(font, size)
                self.c.setFillColor(black)
                self.c.drawString(x, self.y, piece)
                x += self.c.stringWidth(piece, font, size)
            self.y -= leading

    def job(self, title, company_dates, bullets):
        self.ensure(48)
        self.c.setFont("Lora-Bold", BODY)
        self.c.setFillColor(black)
        self.c.drawString(LEFT, self.y, title)
        self.y -= 19
        self.c.setFont("Lora-Italic", BODY)
        self.c.drawString(LEFT, self.y, company_dates)
        self.y -= 20
        for bullet in bullets:
            if isinstance(bullet, str):
                self.rich_para([(bullet, "Lora")], bullet=True)
            else:
                self.rich_para(bullet, bullet=True)
            self.y -= 5  # small gap between bullets
        self.y -= 4

    def header(self):
        # Name
        name = "Gil Pasternak"
        self.c.setFont("Lora-Bold", 13)
        name_w = self.c.stringWidth(name, "Lora-Bold", 13)
        name_x = (PAGE_W - name_w) / 2
        self.c.setFillColor(black)
        self.c.drawString(name_x, self.y, name)
        self.draw_underline(name_x, self.y, name_w, thickness=0.72)
        self.y -= 10

        # Contact bar directly under the name
        bar_h = 38.6
        bar_top = self.y
        bar_y = bar_top - bar_h
        self.c.setFillColor(GRAY_BAR)
        self.c.rect(LEFT, bar_y, CONTENT_W, bar_h, stroke=0, fill=1)

        icon_size = 18.75
        icon_y = bar_y + (bar_h - icon_size) / 2
        text_y = bar_y + (bar_h - BODY) / 2 + 1
        contacts = [
            (ICON_DIR / "img_19.png", "gilpasternak35@gmail.com", 93.25),
            (ICON_DIR / "img_20.png", "(760) 716-9669", 254.87),
            (ICON_DIR / "img_21.png", "15090 Palomino Mesa Rd, SD", 363.97),
        ]
        for path, text, icon_x in contacts:
            self.c.drawImage(
                str(path),
                icon_x,
                icon_y,
                width=icon_size,
                height=icon_size,
                mask="auto",
                preserveAspectRatio=True,
            )
            self.c.setFont("Lora", BODY)
            self.c.setFillColor(black)
            self.c.drawString(icon_x + 22, text_y, text)

        self.y = bar_y - 22

    def build(self):
        self.header()

        self.section_heading("PROFESSIONAL SUMMARY")
        summary = (
            "Research Scientist with a deep passion for leveraging artificial intelligence "
            "to tackle complex, real-world challenges. I've contributed to efforts around "
            "language model development and alignment, with a focus on pushing the "
            "boundaries of understanding and control in modern NLP systems. Gil's interests "
            "lie in research roles in the domains of Natural Language and Alignment."
        )
        self.para(summary)
        self.y -= 8

        self.section_heading("RELEVANT PROFESSIONAL AND RESEARCH EXPERIENCE")

        self.job(
            "Senior Research Scientist",
            "Code Metal / March 2026-Present",
            [
                "Post-Training and Evaluations for code generation and testing.",
            ],
        )

        self.job(
            "Member of Technical Staff, Research",
            "Fastino AI / March 2025-March 2026",
            [
                "Research Scientist working on custom efficient architectures for IE + LLM Agents.",
                [
                    ("First Author: ", "Lora"),
                    (
                        "Beyond Reactivity: Measuring Proactive Problem Solving in LLM Agents",
                        "Lora-Bold",
                    ),
                ],
                [
                    ("Co-author: ", "Lora"),
                    (
                        "GLiNER2: An Efficient Multi-Task Information Extraction System with Schema-Driven Interface.",
                        "Lora-Bold",
                    ),
                ],
            ],
        )

        self.job(
            "NLP Research Engineer",
            "Loris.ai (acquired by Contentsquare) / March 2023-September 2023, March 2024-October 2024",
            [
                (
                    "Product-focused researcher. A few projects include: a deployed "
                    "“Talk to your data” system, deployed content annotation models "
                    "(for analytics product), internal synthetic data product."
                ),
                (
                    "Owned company-wide LLM infrastructure for the intelligent and "
                    "effective use of Language Models. Using this, deployed several "
                    "Language Models (both public and custom) to production."
                ),
            ],
        )

        self.job(
            "Research Assistant",
            "Laboratory for Emerging Intelligence / August 2023-June 2025",
            [
                [
                    ("Co-author: ", "Lora"),
                    (
                        "Measuring Risk of Bias in Biomedical Reports: The RoBBR Benchmark. ",
                        "Lora-Bold",
                    ),
                    (
                        "Built initial version of UCSD “AI Tutor”, currently used across many UCSD classrooms.",
                        "Lora",
                    ),
                ],
                [
                    ("Wrote thesis: ", "Lora"),
                    (
                        "K-Inverse-RFM: A Modified RFM that bridges the gap to Neural Networks for Data-Corrupted Mathematical Tasks",
                        "Lora-Bold",
                    ),
                    (", currently in process of conference submission.", "Lora"),
                ],
            ],
        )

        self.job(
            "Research Assistant",
            "Carter Lab, UCSD Department of Medical Genetics, San Diego / August 2022-Present",
            [
                [
                    (
                        "Worked to develop neural networks to understand SNP Interactions and their contribution to cancer risk. Co-author: ",
                        "Lora",
                    ),
                    (
                        "VADEr: Vision Transformer-Inspired Framework for Polygenic Risk Reveals Underlying Genetic Heterogeneity in Prostate Cancer.",
                        "Lora-Bold",
                    ),
                ],
            ],
        )

        self.job(
            "Bioinformatics-AI Intern",
            "NVIDIA / June 2021 – October 2021",
            [
                (
                    "Created deep learning microservices for drug discovery and parallelized "
                    "deep learning models across GPUs with Kubernetes. Led containerization "
                    "efforts. Tuned models with PyTorch."
                ),
            ],
        )

        self.y -= 6
        self.section_heading("EDUCATION")

        self.c.setFont("Lora-Bold", BODY)
        self.c.drawString(LEFT, self.y, "University of California, San Diego - Masters")
        gpa = "GPA: 4.0"
        self.c.drawString(RIGHT - self.c.stringWidth(gpa, "Lora-Bold", BODY), self.y, gpa)
        self.y -= 19
        self.c.setFont("Lora-Italic", BODY)
        self.c.drawString(LEFT, self.y, "M.S. Computer Science, AI Specialization")
        self.y -= 19
        self.c.drawString(LEFT, self.y, "Relevant Experience")
        self.y -= 20
        for item in [
            "AI: Probabilistic Reasoning and Learning, Machine Learning, Deep Learning, NLP",
            "Seminar Presentations: “Word2Vec”, “The Architecture of GPT-2”",
            "TA for Artificial Intelligence and Theory of Computation",
        ]:
            self.rich_para([(item, "Lora")], bullet=True)
        self.y -= 12

        self.ensure(80)
        self.c.setFont("Lora-Bold", BODY)
        self.c.drawString(LEFT, self.y, "University of California, San Diego - Bachelors")
        gpa = "GPA: 3.968"
        self.c.drawString(RIGHT - self.c.stringWidth(gpa, "Lora-Bold", BODY), self.y, gpa)
        self.y -= 19
        self.c.setFont("Lora-Italic", BODY)
        self.c.drawString(
            LEFT,
            self.y,
            "B.S. Applied Mathematics Major, Computer Science Minor (graduated Mar 2023)",
        )
        self.y -= 19
        self.c.drawString(LEFT, self.y, "Relevant Coursework")
        self.y -= 20
        for item in [
            "Linear Algebra, Calculus, Probability, Stats, Stochastic Processes, Real Analysis, Optimization",
            "Object Oriented Programming, Advanced Data Structures, Systems Programming, Theory of Computation, Theoretical Foundations of Data Science (Algorithms).",
            "Data Science, Machine Learning, Data Mining, Recommender Systems.",
        ]:
            self.rich_para([(item, "Lora")], bullet=True)
        self.y -= 8
        self.para(
            "Recipient of 2022-2023 Physical Sciences Dean's Undergraduate Award for Excellence"
        )

        self.y -= 10
        self.section_heading("ADDITIONAL SKILLS")
        for item in [
            "Deep Learning Frameworks: PyTorch (fluent), Tensorflow (proficient)",
            "Programming Languages + VC: Python (fluent), Java, C, C++, Git, SQL, R",
            "Mathematical Foundations of Neural Networks, Empirical Deep Learning, PCA, Kernels, SVM",
        ]:
            self.rich_para([(item, "Lora")], bullet=True)

        self.c.save()
        print(f"Wrote {OUT}")


if __name__ == "__main__":
    ResumeBuilder().build()
