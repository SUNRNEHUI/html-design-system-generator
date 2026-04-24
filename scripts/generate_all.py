#!/usr/bin/env python3
"""
一键生成所有设计规范文件

Usage:
  python3 generate_all.py <input.html> [output_dir]
"""

import sys
import subprocess
from pathlib import Path


def run_script(script: str, args: list):
    """运行生成脚本"""
    cmd = ["python3", script] + args
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(result.stderr)
    return result.returncode == 0


def main():
    input_file = sys.argv[1] if len(sys.argv) > 1 else "examples/input/index.html"
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "examples/output"
    
    script_dir = Path(__file__).parent
    
    print("=" * 50)
    print("HTML Design System Generator")
    print("=" * 50)
    print(f"Input: {input_file}")
    print(f"Output: {output_dir}")
    print()
    
    # 运行各个生成器
    generators = [
        ("tokens", [input_file, f"{output_dir}/tokens.md"]),
        ("components", [input_file, f"{output_dir}/components.yaml"]),
        ("layouts", [input_file, f"{output_dir}/layouts.yaml"]),
    ]
    
    success = True
    for name, args in generators:
        script = script_dir / f"generate_{name}.py"
        print(f"\n[Step] Generating {name}...")
        if not run_script(str(script), args):
            print(f"  ❌ Failed: {name}")
            success = False
        else:
            print(f"  ✅ Done: {name}")
    
    # 生成 prompt 模板（需要前三层的输出）
    print(f"\n[Step] Generating prompt template...")
    prompt_script = script_dir / "generate_prompts.py"
    if run_script(str(prompt_script), [output_dir, f"{output_dir}/prompt-template.md"]):
        print(f"  ✅ Done: prompt-template.md")
    
    print()
    print("=" * 50)
    print("Generation complete!")
    print("=" * 50)
    
    # 列出生成的文件
    output_path = Path(output_dir)
    print("\nGenerated files:")
    for f in sorted(output_path.glob("*")):
        print(f"  - {f.name}")


if __name__ == "__main__":
    main()
