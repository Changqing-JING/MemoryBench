#!/usr/bin/env python3
import os
import subprocess
import tempfile
import re
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent
COUNT = int(os.environ.get('COUNT', '1'))


def run_and_report(name, cmd):
    """Run a command with /usr/bin/time and extract max RSS."""
    with tempfile.NamedTemporaryFile(mode='w+', delete=False) as tmp:
        tmp_path = tmp.name
    
    try:
        subprocess.run(
            f'/usr/bin/time -v -o {tmp_path} bash -c "{cmd}"',
            shell=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True
        )
        
        with open(tmp_path, 'r') as f:
            content = f.read()
            match = re.search(r'Maximum resident set size \(kbytes\):\s*(\d+)', content)
            max_rss = match.group(1) if match else '0'
        
        return f"{name},{max_rss} KB"
    finally:
        os.unlink(tmp_path)


def main():
    # Build steps
    print("Building...", flush=True)
    subprocess.run(['javac', f'{ROOT_DIR}/java/HelloWorld.java'], check=True)
    subprocess.run(['go', 'build', '-o', f'{ROOT_DIR}/go/hello', f'{ROOT_DIR}/go/main.go'], check=True)
    subprocess.run(
        ['native-image', '-cp', f'{ROOT_DIR}/java', 'HelloWorld', '-o', f'{ROOT_DIR}/java/hello-native'],
        stderr=subprocess.DEVNULL,
        check=True
    )
    subprocess.run(['npm', 'install'], cwd=f'{ROOT_DIR}/as', stdout=subprocess.DEVNULL, check=True)
    subprocess.run(['npm', 'run', 'asbuild'], cwd=f'{ROOT_DIR}/as', stdout=subprocess.DEVNULL, check=True)
    subprocess.run(
        ['cmake', '-B', 'build', '-DCMAKE_BUILD_TYPE=Release', '-DENABLE_DEMO=1', '-DVB_ENABLE_DEV_FEATURE=0'],
        cwd=f'{ROOT_DIR}/wasm-compiler',
        stdout=subprocess.DEVNULL,
        check=True
    )
    subprocess.run(
        ['cmake', '--build', 'build', '--parallel'],
        cwd=f'{ROOT_DIR}/wasm-compiler',
        stdout=subprocess.DEVNULL,
        check=True
    )
    
    # Run benchmarks
    print("language,max_rss_kb")
    
    for _ in range(COUNT):
        print(run_and_report("java-hotspot", f"java -cp {ROOT_DIR}/java HelloWorld"))
        print(run_and_report("java-graalvm", f"java -cp {ROOT_DIR}/java HelloWorld"))
        print(run_and_report("java-graalvm-native", f"{ROOT_DIR}/java/hello-native"))
        print(run_and_report("go", f"{ROOT_DIR}/go/hello"))
        print(run_and_report("javascript", f"d8 {ROOT_DIR}/js/hello.js"))
        print(run_and_report("assemblyscript", f"{ROOT_DIR}/wasm-compiler/build/bin/vb_demo {ROOT_DIR}/as/build/release.wasm"))


if __name__ == '__main__':
    main()
