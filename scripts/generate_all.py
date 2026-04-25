#!/usr/bin/env python3
"""
一键生成所有设计规范文件

Usage:
  python3 generate_all.py [options] <input.html> [output_dir]

Options:
  --format FORMAT    输出格式: html, react, all (default: all)
  --layers LAYERS    生成的层: tokens, components, layouts, prompts (default: all)
  --help            显示帮助信息

Examples:
  python3 generate_all.py input.html output/
  python3 generate_all.py --format react input.html output/
  python3 generate_all.py --layers tokens,components input.html output/
"""

import sys
import subprocess
import argparse
from pathlib import Path


# 支持的 layers
VALID_LAYERS = ['tokens', 'components', 'layouts', 'prompts']
# 支持的格式
VALID_FORMATS = ['html', 'react', 'all']


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='HTML Design System Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument(
        'input_file',
        nargs='?',
        default='examples/input/index.html',
        help='输入 HTML 文件路径 (default: examples/input/index.html)'
    )

    parser.add_argument(
        'output_dir',
        nargs='?',
        default='examples/output',
        help='输出目录路径 (default: examples/output)'
    )

    parser.add_argument(
        '--format', '-f',
        choices=VALID_FORMATS,
        default='all',
        help='输出格式 (default: all)'
    )

    parser.add_argument(
        '--layers', '-l',
        default='all',
        help=f'生成的层，用逗号分隔 (default: all). 可选: {", ".join(VALID_LAYERS)}'
    )

    return parser.parse_args()


def parse_layers(layers_str: str) -> list:
    """解析 layers 字符串"""
    if layers_str.lower() == 'all':
        return VALID_LAYERS.copy()

    layers = [l.strip().lower() for l in layers_str.split(',')]
    invalid = [l for l in layers if l not in VALID_LAYERS]

    if invalid:
        print(f"Warning: 无效的 layers: {invalid}，已忽略")
        layers = [l for l in layers if l in VALID_LAYERS]

    return layers if layers else VALID_LAYERS.copy()


def run_script(script: str, args: list) -> bool:
    """运行生成脚本"""
    cmd = ["python3", script] + args
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    return result.returncode == 0


def main():
    args = parse_args()
    input_file = args.input_file
    output_dir = args.output_dir
    format_type = args.format
    layers = parse_layers(args.layers)

    script_dir = Path(__file__).parent

    print("=" * 50)
    print("HTML Design System Generator")
    print("=" * 50)
    print(f"Input: {input_file}")
    print(f"Output: {output_dir}")
    print(f"Format: {format_type}")
    print(f"Layers: {', '.join(layers)}")
    print()

    # Layer 到脚本的映射
    layer_scripts = {
        'tokens': ('generate_tokens.py', [input_file, f"{output_dir}/tokens.md"]),
        'components': ('generate_components.py', [input_file, f"{output_dir}/components.yaml"]),
        'layouts': ('generate_layouts.py', [input_file, f"{output_dir}/layouts.yaml"]),
        'prompts': ('generate_prompts.py', [output_dir, f"{output_dir}/prompt-template.md"]),
    }

    success = True
    for layer in layers:
        if layer not in layer_scripts:
            continue

        script_name, script_args = layer_scripts[layer]
        script = script_dir / script_name

        print(f"\n[Step] Generating {layer}...")
        if not run_script(str(script), script_args):
            print(f"  ❌ Failed: {layer}")
            success = False
        else:
            print(f"  ✅ Done: {layer}")

    # 额外的 format 特定输出
    if format_type == 'react':
        print(f"\n[Note] React 格式输出需要在 prompt-template.md 中指定")
    elif format_type == 'html':
        print(f"\n[Note] HTML 格式直接生成在 output_dir 中")

    print()
    print("=" * 50)
    print("Generation complete!")
    print("=" * 50)

    # 列出生成的文件
    output_path = Path(output_dir)
    if output_path.exists():
        print("\nGenerated files:")
        for f in sorted(output_path.glob("*")):
            if f.is_file():
                print(f"  - {f.name}")

    # 返回状态
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()