import os
import cv2
from pathlib import Path
from rich.console import Console
from rich.progress import Progress

from analyzer import analyze_image
from quarantine import quarantine_file
from config import SUPPORTED_IMAGE_EXTENSIONS, SUPPORTED_VIDEO_EXTENSIONS

console = Console()

def get_media_files(directory: Path) -> tuple[list[Path], list[Path]]:
    """Walks the directory and returns separate lists for images and videos."""
    images = []
    videos = []
    for root, _, files in os.walk(directory):
        # We don't want to scan our own vault or virtual environments
        if ".nsfw_isolator" in root or "venv" in root or ".git" in root or "node_modules" in root:
            continue
            
        root_path = Path(root)
        for file in files:
            file_path = root_path / file
            ext = file_path.suffix.lower()
            
            if ext in SUPPORTED_IMAGE_EXTENSIONS:
                images.append(file_path)
            elif ext in SUPPORTED_VIDEO_EXTENSIONS:
                videos.append(file_path)
                
    return images, videos

def process_images(image_paths: list[Path]) -> list:
    """Iterates over images, classifies them, and quarantines if needed."""
    quarantined = []
    if not image_paths:
        return quarantined
        
    with Progress() as progress:
        task = progress.add_task("[cyan]Scanning Images...", total=len(image_paths))
        
        for file_path in image_paths:
            result = analyze_image(str(file_path))
            
            if result.get("error"):
                console.print(f"[dim red]Error processing {file_path}: {result['error']}[/dim red]")
            elif result["is_nsfw"]:
                quarantine_file(str(file_path), result["confidence"], is_video=False)
                quarantined.append((str(file_path), result["confidence"], "Image"))
                
            progress.advance(task)
    return quarantined

def process_video_frames(video_path: Path) -> dict:
    """
    Extracts frames from a video every few seconds.
    If ANY frame is highly confident NSFW, the whole video is flagged.
    """
    try:
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            return {"is_nsfw": False, "confidence": 0.0, "error": "Could not open video"}
            
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Guard against weird video metadata
        if fps <= 0 or total_frames <= 0:
            return {"is_nsfw": False, "confidence": 0.0, "error": "Invalid FPS/Frame metadata"}
            
        # We check 1 frame every 3 seconds to be extremely fast
        check_interval_frames = int(fps * 3) 
        if check_interval_frames == 0:
            check_interval_frames = 1
            
        frame_idx = 0
        highest_nsfw_score = 0.0
        
        while frame_idx < total_frames:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            if not ret:
                break
                
            # OpenCV loads as BGR, convert to RGB for standard processing/saving
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Save frame temporarily to check
            temp_path = f"/tmp/nsfw_temp_frame_{os.getpid()}.jpg"
            # cv2.imwrite expects BGR back, but we can just use the BGR frame we have
            cv2.imwrite(temp_path, frame) 
            
            result = analyze_image(temp_path)
            
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
            if result.get("error") is None:
                if result["confidence"] > highest_nsfw_score:
                    highest_nsfw_score = result["confidence"]
                    
                # Early exit if we hit a definite NSFW frame
                if result["is_nsfw"]:
                    cap.release()
                    return {"is_nsfw": True, "confidence": highest_nsfw_score, "error": None}
                    
            frame_idx += check_interval_frames
            
        cap.release()
        return {"is_nsfw": False, "confidence": highest_nsfw_score, "error": None}
        
    except Exception as e:
        return {"is_nsfw": False, "confidence": 0.0, "error": str(e)}

def process_videos(video_paths: list[Path]) -> list:
    """Iterates over videos, extracts frames, classifies them, and quarantines if needed."""
    quarantined = []
    if not video_paths:
        return quarantined
        
    with Progress() as progress:
        task = progress.add_task("[magenta]Scanning Videos...", total=len(video_paths))
        
        for file_path in video_paths:
            result = process_video_frames(file_path)
            
            if result.get("error"):
                console.print(f"[dim red]Error processing {file_path}: {result['error']}[/dim red]")
            elif result["is_nsfw"]:
                quarantine_file(str(file_path), result["confidence"], is_video=True)
                quarantined.append((str(file_path), result["confidence"], "Video"))
                
            progress.advance(task)
    return quarantined

def scan_directory(directory: Path):
    """Main orchestration function to grab all files and process them."""
    directory = Path(directory).resolve()
    images, videos = get_media_files(directory)
    
    console.print(f"\n[bold blue]Scan Target:[/bold blue] {directory}")
    console.print(f"Found [bold cyan]{len(images)} Images[/bold cyan] and [bold magenta]{len(videos)} Videos[/bold magenta].\n")
    
    all_quarantined = []
    if images:
        all_quarantined.extend(process_images(images))
    if videos:
        all_quarantined.extend(process_videos(videos))
        
    console.print("\n✨ [bold green]Scan Complete![/bold green] ✨\n")
    
    from config import DRY_RUN
    if all_quarantined:
        from rich.table import Table
        table = Table(title="[bold red]Explicit Media Found[/bold red]")
        table.add_column("Type", justify="center", style="cyan")
        table.add_column("File Path", style="dim")
        table.add_column("Confidence", justify="right", style="green")
        table.add_column("Action", style="magenta")
        
        action_text = "[yellow]Dry Run (Skipped)[/yellow]" if DRY_RUN else "[red]Quarantined[/red]"
        
        for path, conf, media_type in all_quarantined:
            path_display = path if len(path) < 60 else "..." + path[-57:]
            table.add_row(media_type, path_display, f"{conf*100:.1f}%", action_text)
            
        console.print(table)
    else:
        console.print("[dim green]No explicit media found in this directory.[/dim green]")
