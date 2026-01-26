#!/usr/bin/env python3
"""
jinno-ai組織の全リポジトリをクローンするスクリプト

Usage:
    python clone_all_repos.py [OPTIONS]
    
Options:
    --target-dir: クローン先ディレクトリ (デフォルト: ~/）
    --org: GitHub組織名 (デフォルト: jinno-ai)
    --dry-run: 実際にクローンせずに対象を表示
    --token: GitHub Personal Access Token (プライベートリポにアクセスする場合)
"""

import os
import subprocess
from pathlib import Path
from typing import Optional

import httpx
import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table
from rich.text import Text
from rich import box

app = typer.Typer(
    name="clone-all-repos",
    help="🚀 GitHub組織の全リポジトリをクローンするツール",
    add_completion=False,
)
console = Console()


def get_org_repos(org: str, token: Optional[str] = None) -> list[dict]:
    """GitHub APIで組織/ユーザーのリポジトリ一覧を取得"""
    repos = []
    page = 1
    per_page = 100
    
    headers = {"Accept": "application/vnd.github.v3+json"}
    if token:
        headers["Authorization"] = f"token {token}"
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]リポジトリ一覧を取得中..."),
        console=console,
    ) as progress:
        progress.add_task("fetch", total=None)
        
        # まず組織として試す
        url = f"https://api.github.com/orgs/{org}/repos?page=1&per_page=1"
        test_response = httpx.get(url, headers=headers, timeout=30)
        
        # 組織でなければユーザーとして試す
        if test_response.status_code == 404:
            api_type = "users"
        else:
            api_type = "orgs"
        
        while True:
            url = f"https://api.github.com/{api_type}/{org}/repos?page={page}&per_page={per_page}"
            response = httpx.get(url, headers=headers, timeout=30)
            
            if response.status_code == 404:
                console.print(f"[red]❌ '{org}' が見つかりません（組織/ユーザーどちらも）[/red]")
                raise typer.Exit(1)
            elif response.status_code == 403:
                console.print("[red]❌ APIレート制限に達しました。--token オプションで認証してください[/red]")
                raise typer.Exit(1)
            elif response.status_code != 200:
                console.print(f"[red]❌ APIエラー: {response.status_code}[/red]")
                raise typer.Exit(1)
            
            data = response.json()
            if not data:
                break
            
            repos.extend(data)
            page += 1
    
    return repos


def clone_repo(clone_url: str, target_path: Path) -> tuple[bool, str]:
    """リポジトリをクローン"""
    try:
        result = subprocess.run(
            ["git", "clone", "--depth=1", clone_url, str(target_path)],
            capture_output=True,
            text=True,
            timeout=300,
        )
        if result.returncode == 0:
            return True, "成功"
        else:
            return False, result.stderr.strip()
    except subprocess.TimeoutExpired:
        return False, "タイムアウト"
    except Exception as e:
        return False, str(e)


@app.command()
def main(
    target_dir: Path = typer.Option(
        Path.home(),
        "--target-dir", "-t",
        help="クローン先ディレクトリ",
    ),
    org: str = typer.Option(
        "jinno-ai",
        "--org", "-o",
        help="GitHub組織名",
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run", "-n",
        help="実際にクローンせずに対象を表示",
    ),
    token: Optional[str] = typer.Option(
        None,
        "--token",
        envvar="GITHUB_TOKEN",
        help="GitHub Personal Access Token（環境変数 GITHUB_TOKEN も可）",
    ),
):
    """
    🚀 jinno-ai組織の全リポジトリをクローン
    
    既存のディレクトリがある場合はスキップします。
    """
    # ヘッダー表示
    console.print(Panel.fit(
        f"[bold cyan]GitHub Clone All Repos[/bold cyan]\n"
        f"[dim]組織: {org} → {target_dir}[/dim]",
        border_style="cyan",
    ))
    console.print()
    
    # リポジトリ一覧取得
    repos = get_org_repos(org, token)
    
    if not repos:
        console.print("[yellow]⚠️ リポジトリが見つかりませんでした[/yellow]")
        raise typer.Exit(0)
    
    console.print(f"[green]✓ {len(repos)} 個のリポジトリを発見[/green]\n")
    
    # 分類
    to_clone = []
    to_skip = []
    
    for repo in repos:
        name = repo["name"]
        target_path = target_dir / name
        
        if target_path.exists():
            to_skip.append((repo, target_path, "既存ディレクトリ"))
        else:
            to_clone.append((repo, target_path))
    
    # テーブル表示
    table = Table(
        title="📋 リポジトリ一覧",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold magenta",
    )
    table.add_column("リポジトリ", style="cyan")
    table.add_column("説明", style="dim", max_width=40)
    table.add_column("ステータス", justify="center")
    table.add_column("クローン先", style="dim")
    
    for repo, path in to_clone:
        desc = repo.get("description") or "-"
        if len(desc) > 40:
            desc = desc[:37] + "..."
        table.add_row(
            repo["name"],
            desc,
            Text("🔄 クローン予定", style="green"),
            str(path),
        )
    
    for repo, path, reason in to_skip:
        desc = repo.get("description") or "-"
        if len(desc) > 40:
            desc = desc[:37] + "..."
        table.add_row(
            repo["name"],
            desc,
            Text(f"⏭️ スキップ ({reason})", style="yellow"),
            str(path),
        )
    
    console.print(table)
    console.print()
    
    # サマリー表示
    console.print(Panel(
        f"[green]クローン予定: {len(to_clone)}[/green]  |  "
        f"[yellow]スキップ: {len(to_skip)}[/yellow]",
        title="📊 サマリー",
        border_style="blue",
    ))
    console.print()
    
    if dry_run:
        console.print("[dim]--dry-run モードのため、実際のクローンは行いません[/dim]")
        raise typer.Exit(0)
    
    if not to_clone:
        console.print("[green]✅ すべてのリポジトリは既にクローン済みです[/green]")
        raise typer.Exit(0)
    
    # 確認
    if not typer.confirm(f"\n{len(to_clone)} 個のリポジトリをクローンしますか？"):
        console.print("[yellow]キャンセルしました[/yellow]")
        raise typer.Exit(0)
    
    console.print()
    
    # クローン実行
    success_count = 0
    fail_count = 0
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[bold]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        TextColumn("[dim]{task.fields[status]}[/dim]"),
        console=console,
    ) as progress:
        task = progress.add_task(
            "クローン中...",
            total=len(to_clone),
            status="",
        )
        
        for repo, path in to_clone:
            name = repo["name"]
            clone_url = repo["clone_url"]
            
            progress.update(task, description=f"[cyan]{name}[/cyan]", status="クローン中...")
            
            success, message = clone_repo(clone_url, path)
            
            if success:
                success_count += 1
                progress.update(task, status=f"[green]✓ 成功[/green]")
            else:
                fail_count += 1
                progress.update(task, status=f"[red]✗ {message}[/red]")
            
            progress.advance(task)
    
    console.print()
    
    # 最終結果
    result_style = "green" if fail_count == 0 else "yellow"
    console.print(Panel(
        f"[green]✅ 成功: {success_count}[/green]  |  "
        f"[red]❌ 失敗: {fail_count}[/red]  |  "
        f"[yellow]⏭️ スキップ: {len(to_skip)}[/yellow]",
        title="🎉 完了",
        border_style=result_style,
    ))


if __name__ == "__main__":
    app()
