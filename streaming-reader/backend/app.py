import os
import re
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

app = FastAPI(title="Streaming Reader API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STORY_ROOT = Path(__file__).parent.parent.parent
AUDIO_PATTERN = re.compile(r'\[([^\]]+\.wav)\]')

class FileNode(BaseModel):
    name: str
    path: str
    type: str
    children: Optional[List["FileNode"]] = None

class ChapterContent(BaseModel):
    title: str
    content: str
    audio_links: List[str]
    prev_chapter: Optional[str] = None
    next_chapter: Optional[str] = None

class Settings(BaseModel):
    api_link: str = ""

class NavigationInfo(BaseModel):
    prev_chapter: Optional[str] = None
    next_chapter: Optional[str] = None
    prev_book: Optional[str] = None
    next_book: Optional[str] = None

settings: Settings = Settings()

def get_file_tree(root_path: Path, current_path: Path) -> List[FileNode]:
    nodes = []
    try:
        items = sorted(current_path.iterdir(), key=lambda x: x.name)
        for item in items:
            relative_path = str(item.relative_to(root_path))
            if item.is_dir():
                children = get_file_tree(root_path, item)
                if children:
                    nodes.append(FileNode(
                        name=item.name,
                        path=relative_path,
                        type="directory",
                        children=children
                    ))
            elif item.suffix == ".txt":
                nodes.append(FileNode(
                    name=item.stem,
                    path=relative_path,
                    type="file"
                ))
    except (PermissionError, OSError):
        pass
    return nodes

def parse_audio_links(content: str) -> List[str]:
    matches = AUDIO_PATTERN.findall(content)
    return matches

def get_sorted_books(root_path: Path) -> List[Path]:
    xt_path = root_path / "XT"
    if not xt_path.exists():
        return []
    books = sorted([d for d in xt_path.iterdir() if d.is_dir()], key=lambda x: x.name)
    return books

def get_sorted_chapters(book_path: Path) -> List[Path]:
    if not book_path.exists():
        return []
    chapters = sorted([f for f in book_path.iterdir() if f.suffix == ".txt"], key=lambda x: x.name)
    return chapters

def get_navigation_info(root_path: Path, file_path: Path) -> NavigationInfo:
    info = NavigationInfo()
    
    books = get_sorted_books(root_path)
    current_book = file_path.parent
    
    chapters = get_sorted_chapters(current_book)
    chapter_names = [c.name for c in chapters]
    
    try:
        current_index = chapter_names.index(file_path.name)
        
        if current_index > 0:
            info.prev_chapter = str(chapters[current_index - 1].relative_to(root_path))
        if current_index < len(chapters) - 1:
            info.next_chapter = str(chapters[current_index + 1].relative_to(root_path))
    except ValueError:
        pass
    
    try:
        book_names = [b.name for b in books]
        current_book_index = book_names.index(current_book.name)
        
        if current_book_index > 0:
            prev_book_chapters = get_sorted_chapters(books[current_book_index - 1])
            if prev_book_chapters:
                info.prev_book = str(prev_book_chapters[-1].relative_to(root_path))
        
        if current_book_index < len(books) - 1:
            next_book_chapters = get_sorted_chapters(books[current_book_index + 1])
            if next_book_chapters:
                info.next_book = str(next_book_chapters[0].relative_to(root_path))
    except ValueError:
        pass
    
    return info

@app.get("/api/books")
async def get_books():
    tree = get_file_tree(STORY_ROOT, STORY_ROOT)
    return {"books": tree}

@app.get("/api/chapter/{file_path:path}")
async def get_chapter(file_path: str):
    full_path = STORY_ROOT / file_path
    
    if not full_path.exists() or not full_path.is_file():
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    try:
        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read file: {str(e)}")
    
    audio_links = parse_audio_links(content)
    
    nav_info = get_navigation_info(STORY_ROOT, full_path)
    
    first_line = content.split('\n')[0].strip() if content else ""
    title = full_path.stem
    if first_line.startswith("##"):
        title = first_line.lstrip("#").strip()
    
    return ChapterContent(
        title=title,
        content=content,
        audio_links=audio_links,
        prev_chapter=nav_info.prev_chapter,
        next_chapter=nav_info.next_chapter
    )

@app.get("/api/settings")
async def get_settings():
    return settings

@app.post("/api/settings")
async def update_settings(new_settings: Settings):
    global settings
    settings = new_settings
    return {"message": "Settings updated successfully", "settings": settings}

@app.get("/api/navigation/{file_path:path}")
async def get_navigation(file_path: str):
    full_path = STORY_ROOT / file_path
    
    if not full_path.exists() or not full_path.is_file():
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    nav_info = get_navigation_info(STORY_ROOT, full_path)
    return nav_info

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
