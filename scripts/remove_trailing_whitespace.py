import os

def remove_trailing_whitespace(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Strip trailing whitespace from each line
    lines = [line.rstrip() + '\n' for line in lines]
    
    # Write back to file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)


def process_directory(directory):
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                remove_trailing_whitespace(file_path)


if __name__ == '__main__':
    # Process src and tests directories
    process_directory('src')
    process_directory('tests')
