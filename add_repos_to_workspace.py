#!/usr/bin/env python3
"""
クローンしたリポジトリをVSCodeワークスペースに追加するスクリプト

Usage:
    python add_repos_to_workspace.py [OPTIONS]
"""

import json
import os
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

app = typer.Typer(
    name="add-repos-to-workspace",
    help="🔧 クローンしたリポジトリをVSCodeワークスペースに追加",
    add_completion=False,
)
console = Console()


def find_workspace_files(search_dir: Path) -> list[Path]:
    """ワークスペースファイルを検索"""
    workspace_files = []
    
    # 指定ディレクトリ直下を検索
    for f in search_dir.glob("*.code-workspace"):
        workspace_files.append(f)
    
    # サブディレクトリも1階層だけ検索
    for subdir in search_dir.iterdir():
        if subdir.is_dir():
            for f in subdir.glob("*.code-workspace"):
                workspace_files.append(f)
    
    return sorted(workspace_files)


def get_jinno_ai_repos(home_dir: Path) -> list[Path]:
    """jinno-aiのリポジトリ（クローン済み）を検出"""
    # jinno-aiのリポジトリ名リスト（GitHub APIから取得したもの相当）
    known_repos = [
        "llm-agent-framework",
        "micro-instruction-engineering",
        "multilingual-sentiment-analyzer",
        "realtime-edge-detection",
        "screen-time-slack-reporter-android",
        "enterprise-rag-system",
        "jinno-ai",
        "jinno-ai-portfolio-kit",
    ]
    
    found_repos = []
    for repo_name in known_repos:
        repo_path = home_dir / repo_name
        if repo_path.exists() and repo_path.is_dir():
            # .gitディレクトリがあればリポジトリと判定
            if (repo_path / ".git").exists():
                found_repos.append(repo_path)
    
    return found_repos


@app.command()
def main(
    workspace: Optional[Path] = typer.Option(
        None,
        "--workspace", "-w",
        help="ワークスペースファイル（未指定時は自動検出）",
    ),
    home_dir: Path = typer.Option(
        Path.home(),
        "--home-dir",
        help="リポジトリの検索ディレクトリ",
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run", "-n",
        help="実際に変更せずに対象を表示",
    ),
):
    """
    🔧 jinno-aiリポジトリをVSCodeワークスペースに追加
    
    クローン済みのリポジトリを検出し、ワークスペースに追加します。
    """
    console.print(Panel.fit(
        "[bold cyan]Add Repos to VSCode Workspace[/bold cyan]",
        border_style="cyan",
    ))
    console.print()
    
    # ワークスペースファイルの検出/選択
    if workspace is None:
        console.print("[bold]🔍 ワークスペースファイルを検索中...[/bold]")
        workspace_files = find_workspace_files(home_dir)
        
        if not workspace_files:
            console.print("[red]❌ ワークスペースファイルが見つかりません[/red]")
            raise typer.Exit(1)
        
        # テーブル表示
        table = Table(
            title="📁 検出されたワークスペースファイル",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold magenta",
        )
        table.add_column("番号", style="cyan", justify="center")
        table.add_column("ファイル名", style="green")
        table.add_column("パス", style="dim")
        
        for i, ws_file in enumerate(workspace_files, 1):
            table.add_row(
                str(i),
                ws_file.name,
                str(ws_file.parent),
            )
        
        console.print(table)
        console.print()
        
        # 選択
        choice = typer.prompt(
            "使用するワークスペースの番号を入力",
            type=int,
            default=1,
        )
        
        if choice < 1 or choice > len(workspace_files):
            console.print("[red]❌ 無効な番号です[/red]")
            raise typer.Exit(1)
        
        workspace = workspace_files[choice - 1]
    
    if not workspace.exists():
        console.print(f"[red]❌ ファイルが見つかりません: {workspace}[/red]")
        raise typer.Exit(1)
    
    console.print(f"[green]✓ ワークスペース: {workspace.name}[/green]")
    console.print()
    
    # 現在のワークスペース設定を読み込み
    try:
        with open(workspace, "r", encoding="utf-8") as f:
            ws_data = json.load(f)
    except json.JSONDecodeError as e:
        console.print(f"[red]❌ JSONパースエラー: {e}[/red]")
        raise typer.Exit(1)
    
    current_folders = ws_data.get("folders", [])
    
    # 現在のフォルダパスを正規化
    workspace_dir = workspace.parent
    current_paths = set()
    for folder in current_folders:
        folder_path = folder.get("path", "")
        if folder_path:
            # 絶対パスに変換
            if Path(folder_path).is_absolute():
                abs_path = Path(folder_path).resolve()
            else:
                abs_path = (workspace_dir / folder_path).resolve()
            current_paths.add(abs_path)
    
    # jinno-aiリポジトリを検出
    console.print("[bold]🔍 jinno-aiリポジトリを検索中...[/bold]")
    repos = get_jinno_ai_repos(home_dir)
    
    if not repos:
        console.print("[yellow]⚠️ リポジトリが見つかりません[/yellow]")
        raise typer.Exit(0)
    
    # 追加対象を分類
    to_add = []
    already_added = []
    
    for repo_path in repos:
        abs_path = repo_path.resolve()
        if abs_path in current_paths:
            already_added.append(repo_path)
        else:
            to_add.append(repo_path)
    
    # テーブル表示
    table = Table(
        title="📋 リポジトリ一覧",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold magenta",
    )
    table.add_column("リポジトリ", style="cyan")
    table.add_column("ステータス", justify="center")
    table.add_column("パス", style="dim")
    
    for repo in to_add:
        table.add_row(
            repo.name,
            "[green]🔄 追加予定[/green]",
            str(repo),
        )
    
    for repo in already_added:
        table.add_row(
            repo.name,
            "[yellow]⏭️ 追加済み[/yellow]",
            str(repo),
        )
    
    console.print(table)
    console.print()
    
    # サマリー
    console.print(Panel(
        f"[green]追加予定: {len(to_add)}[/green]  |  "
        f"[yellow]追加済み: {len(already_added)}[/yellow]",
        title="📊 サマリー",
        border_style="blue",
    ))
    console.print()
    
    if dry_run:
        console.print("[dim]--dry-run モードのため、変更は行いません[/dim]")
        raise typer.Exit(0)
    
    if not to_add:
        console.print("[green]✅ すべてのリポジトリは既に追加済みです[/green]")
        raise typer.Exit(0)
    
    # 確認
    if not typer.confirm(f"\n{len(to_add)} 個のリポジトリをワークスペースに追加しますか？"):
        console.print("[yellow]キャンセルしました[/yellow]")
        raise typer.Exit(0)
    
    # ワークスペースを更新
    for repo in to_add:
        # ワークスペースファイルからの相対パスを計算
        try:
            rel_path = repo.resolve().relative_to(workspace_dir.resolve())
            path_str = str(rel_path)
        except ValueError:
            # 相対パスにできない場合は絶対パス
            path_str = str(repo.resolve())
        
        current_folders.append({"path": path_str})
    
    ws_data["folders"] = current_folders
    
    # バックアップを作成
    backup_path = workspace.with_suffix(".code-workspace.bak")
    import shutil
    shutil.copy(workspace, backup_path)
    console.print(f"[dim]バックアップ: {backup_path}[/dim]")
    
    # 保存
    with open(workspace, "w", encoding="utf-8") as f:
        json.dump(ws_data, f, indent="\t", ensure_ascii=False)
    
    console.print()
    console.print(Panel(
        f"[green]✅ {len(to_add)} 個のリポジトリを追加しました[/green]\n"
        f"[dim]ワークスペースを再読み込みしてください（Ctrl+Shift+P → Reload Window）[/dim]",
        title="🎉 完了",
        border_style="green",
    ))


if __name__ == "__main__":
    app()
