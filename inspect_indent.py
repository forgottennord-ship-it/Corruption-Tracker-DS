
with open(r'c:\Users\ccuk\corruption_tracker_ds\app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start = 77 # 0-indexed, so line 78
end = 83   # line 83

for i in range(start, end):
    print(f"Line {i+1}: {repr(lines[i])}")
