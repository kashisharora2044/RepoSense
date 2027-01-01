CHUNK_SIZE = 25  # lines per chunk
OVERLAP = 5      # lines shared with the previous chunk


def split_into_chunks(files):
    """Split each file into overlapping chunks that remember their line numbers."""
    chunks = []
    for file in files:
        lines = file["content"].splitlines()

        for start in range(0, len(lines), CHUNK_SIZE - OVERLAP):
            part = lines[start:start + CHUNK_SIZE]
            text = "\n".join(part)

            if text.strip():  # skip blank chunks
                chunks.append({
                    "path": file["path"],
                    "start_line": start + 1,  # humans count from 1
                    "end_line": start + len(part),
                    "text": text,
                })

            if start + CHUNK_SIZE >= len(lines):
                break  # we have reached the end of the file
    return chunks
