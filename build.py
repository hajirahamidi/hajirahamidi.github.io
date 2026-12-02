import os
import datetime

# Your 10 research sub-directories and their descriptions
RESEARCH_TOPICS = {
    "politics": "Current governance, political systems, policy, and institutions",
    "political-science": "Comparative politics, political behavior, methodology, and empirics",
    "political-theory-philosophy": "Political thought, ideology, justice, statehood, and power",
    "philosophy": "Ethics, epistemology, metaphysics, logic, and thinkers",
    "economics": "Microeconomics, macroeconomics, markets, and economic models",
    "history": "Historical events, eras, timelines, and primary source notes",
    "ir": "International relations, diplomacy, geopolitics, and global order",
    "political-economy": "Interaction of states, markets, class, trade, and power",
    "economic-history": "Historical development of economies, crises, trade, and industry",
    "modern-info": "Contemporary affairs, media, technology, and current research",
}

def extract_summary(filepath):
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                clean = line.strip()
                if not clean or set(clean) <= {"=", "-", "*", "#"}:
                    continue
                if clean.upper().startswith(("TITLE:", "SUMMARY:")):
                    return clean.split(":", 1)[1].strip()
                if clean.upper().startswith(("DATE:", "CATEGORY:")):
                    continue
                return clean[:80] + ("..." if len(clean) > 80 else "")
    except Exception:
        pass
    return "Plain text document"

def format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    return f"{max(1, round(size_bytes / 1024))} KB"

def scan_txt_files(folder_path):
    entries = []
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
    for fname in sorted(os.listdir(folder_path), reverse=True):
        if fname.lower().endswith(".txt"):
            full_path = os.path.join(folder_path, fname)
            stat = os.stat(full_path)
            mod_date = datetime.date.fromtimestamp(stat.st_mtime).isoformat()
            entries.append({
                "filename": fname,
                "size": format_size(stat.st_size),
                "date": mod_date,
                "mtime": stat.st_mtime,
                "summary": extract_summary(full_path),
            })
    return entries

def build_html_page(title, banner, back_link, back_text, intro, table_headers, rows_html, css_path):
    headers_html = "".join(f"<th>{h}</th>" for h in table_headers)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{title}</title>
  <link rel="stylesheet" href="{css_path}">
</head>
<body>
  <div class="banner">{banner}</div>
  <div class="nav">[ <a href="{back_link}">{back_text}</a> ]</div>
  <p>{intro}</p>
  <table class="directory">
    <tr>{headers_html}</tr>
    {rows_html}
  </table>
</body>
</html>
"""

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    all_recent = []

    # 1. Build /diary/index.html
    diary_dir = os.path.join(base_dir, "diary")
    diary_entries = scan_txt_files(diary_dir)
    diary_rows = ""
    for e in diary_entries:
        diary_rows += f'<tr><td><a href="{e["filename"]}">{e["filename"]}</a></td><td class="size">{e["date"]}</td><td>{e["summary"]}</td></tr>\n'
        all_recent.append((e["mtime"], f'diary/{e["filename"]}', e["filename"], "/diary/", e["summary"]))
    if not diary_rows:
        diary_rows = '<tr><td colspan="3">No entries yet.</td></tr>'

    with open(os.path.join(diary_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(build_html_page(
            "DIRECTORY: /DIARY/",
            "D I R E C T O R Y : / D I A R Y /",
            "../index.html",
            ".. (BACK TO HOME)",
            "Chronological day-by-day study tracker and personal logs.",
            ["FILENAME", "DATE", "SUMMARY"],
            diary_rows,
            "../style.css"
        ))

    # 2. Build /research/index.html and all 10 topic index.html files
    research_dir = os.path.join(base_dir, "research")
    if not os.path.exists(research_dir):
        os.makedirs(research_dir)

    research_hub_rows = ""
    for topic, desc in RESEARCH_TOPICS.items():
        topic_dir = os.path.join(research_dir, topic)
        topic_entries = scan_txt_files(topic_dir)
        count = len(topic_entries)
        research_hub_rows += f'<tr><td><a href="{topic}/index.html">[ {topic}/ ]</a></td><td class="size">{count} files</td><td>{desc}</td></tr>\n'

        topic_rows = ""
        for e in topic_entries:
            topic_rows += f'<tr><td><a href="{e["filename"]}">{e["filename"]}</a></td><td class="size">{e["size"]}</td><td>{e["summary"]}</td></tr>\n'
            all_recent.append((e["mtime"], f'research/{topic}/{e["filename"]}', e["filename"], f"/{topic}/", e["summary"]))
        if not topic_rows:
            topic_rows = '<tr><td colspan="3">No research files in this directory yet.</td></tr>'

        spaced_topic = " ".join(topic.upper())
        with open(os.path.join(topic_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(build_html_page(
                f"DIRECTORY: /RESEARCH/{topic.upper()}/",
                f"/ R E S E A R C H / {spaced_topic} /",
                "../index.html",
                ".. (BACK TO RESEARCH)",
                desc,
                ["FILENAME", "SIZE", "DESCRIPTION"],
                topic_rows,
                "../../style.css"
            ))

    with open(os.path.join(research_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(build_html_page(
            "DIRECTORY: /RESEARCH/",
            "D I R E C T O R Y : / R E S E A R C H /",
            "../index.html",
            ".. (BACK TO HOME)",
            "Select a research sub-directory below:",
            ["SUB-DIRECTORY", "COUNT", "TOPIC"],
            research_hub_rows,
            "../style.css"
        ))

    # 3. Build main /index.html with the 10 most recent files across the whole site
    all_recent.sort(key=lambda x: x[0], reverse=True)
    recent_rows = ""
    for _, href, fname, folder, summary in all_recent[:10]:
        recent_rows += f'<tr><td><a href="{href}">{fname}</a></td><td class="size">{folder}</td><td>{summary}</td></tr>\n'
    if not recent_rows:
        recent_rows = '<tr><td colspan="3">Drop .txt files into diary/ or research/ and run build.py!</td></tr>'

    main_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>MY ARCHIVE</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <div class="banner">M Y &nbsp; A R C H I V E</div>
  <div class="nav">
    [ <a href="diary/index.html">DIARY & STUDY LOGS</a> ]
    [ <a href="research/index.html">RESEARCH DIRECTORY</a> ]
  </div>
  <p>Welcome to my personal textfile archive, study tracker, and research directory.</p>
  <hr style="border: 1px dashed #33ff33; margin: 25px 0;">
  <h3>[ RECENT ADDITIONS ]</h3>
  <table class="directory">
    <tr><th>FILENAME</th><th>FOLDER</th><th>SUMMARY</th></tr>
    {recent_rows}
  </table>
</body>
</html>
"""
    with open(os.path.join(base_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(main_html)

    print("Success! All index.html pages have been updated.")

if __name__ == "__main__":
    main()
