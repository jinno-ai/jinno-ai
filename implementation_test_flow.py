#!/usr/bin/env python3
"""
Implementation Test Flow for jinno-ai Repository

This script provides a basic implementation and testing workflow
for validating repository functionality and code quality.
"""

import subprocess
import sys
from pathlib import Path
from typing import List, Tuple


class ImplementationTestFlow:
    """Basic implementation test flow for repository validation."""

    def __init__(self, repo_path: Path = Path.cwd()):
        self.repo_path = repo_path
        self.results: List[Tuple[str, bool, str]] = []

    def run_test(self, name: str, command: List[str]) -> bool:
        """Run a test command and record results."""
        print(f"Running: {name}...")
        try:
            result = subprocess.run(
                command,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            success = result.returncode == 0
            output = result.stdout if success else result.stderr
            self.results.append((name, success, output))
            
            if success:
                print(f"✓ {name} passed")
            else:
                print(f"✗ {name} failed")
                print(f"  Error: {output[:200]}")
            return success
        except subprocess.TimeoutExpired:
            print(f"✗ {name} timed out")
            self.results.append((name, False, "Timeout"))
            return False
        except Exception as e:
            print(f"✗ {name} error: {e}")
            self.results.append((name, False, str(e)))
            return False

    def test_python_syntax(self) -> bool:
        """Test Python files for syntax errors."""
        print("\n🔍 Testing Python syntax...")
        python_files = list(self.repo_path.rglob("*.py"))
        if not python_files:
            print("  No Python files found")
            return True

        all_valid = True
        for py_file in python_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    compile(f.read(), py_file, 'exec')
                print(f"  ✓ {py_file.name}")
            except SyntaxError as e:
                print(f"  ✗ {py_file.name}: {e}")
                all_valid = False

        return all_valid

    def test_documentation_exists(self) -> bool:
        """Test that key documentation files exist."""
        print("\n📄 Testing documentation...")
        required_docs = ["README.md", "AGENTS.md", "CLAUDE.md"]
        all_exist = True
        
        for doc in required_docs:
            doc_path = self.repo_path / doc
            exists = doc_path.exists()
            if exists:
                print(f"  ✓ {doc} exists")
            else:
                print(f"  ✗ {doc} missing")
                all_exist = False
        
        return all_exist

    def test_git_status(self) -> bool:
        """Test git repository status."""
        print("\n🔧 Testing git status...")
        return self.run_test(
            "Git status check",
            ["git", "status", "--porcelain"]
        )

    def test_dependencies(self) -> bool:
        """Test if requirements.txt is valid."""
        print("\n📦 Testing dependencies...")
        req_file = self.repo_path / "requirements.txt"
        if not req_file.exists():
            print("  ⚠ requirements.txt not found")
            return True

        try:
            with open(req_file, 'r') as f:
                lines = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                print(f"  ✓ Found {len(lines)} dependencies")
                return True
        except Exception as e:
            print(f"  ✗ Error reading requirements.txt: {e}")
            return False

    def run_all_tests(self) -> bool:
        """Run all tests in the implementation flow."""
        print("🚀 Starting Implementation Test Flow")
        print("=" * 50)

        tests = [
            ("Python Syntax", self.test_python_syntax),
            ("Documentation", self.test_documentation_exists),
            ("Dependencies", self.test_dependencies),
            ("Git Status", self.test_git_status),
        ]

        results = []
        for test_name, test_func in tests:
            try:
                result = test_func()
                results.append((test_name, result))
            except Exception as e:
                print(f"✗ {test_name} crashed: {e}")
                results.append((test_name, False))

        print("\n" + "=" * 50)
        print("📊 Test Results Summary")
        print("-" * 50)

        passed = sum(1 for _, result in results if result)
        total = len(results)

        for test_name, result in results:
            status = "✓ PASS" if result else "✗ FAIL"
            print(f"{status}: {test_name}")

        print("-" * 50)
        print(f"Total: {passed}/{total} tests passed")

        if passed == total:
            print("🎉 All tests passed!")
            return True
        else:
            print("⚠️  Some tests failed")
            return False


def main():
    """Main entry point for implementation test flow."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Run implementation test flow for repository"
    )
    parser.add_argument(
        "--path",
        type=Path,
        default=Path.cwd(),
        help="Path to repository (default: current directory)"
    )
    
    args = parser.parse_args()
    
    flow = ImplementationTestFlow(args.path)
    success = flow.run_all_tests()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()