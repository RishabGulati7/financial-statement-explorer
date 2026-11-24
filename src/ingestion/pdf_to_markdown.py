from pathlib import Path
import pymupdf4llm


class PDFToMarkdownConverter:

    encoding = "utf-8"

    def convertToMarkdown(self, pdf_path, output_dir):
        """Convert a PDF file to a Markdown file.

        Args:
            pdf_path: Path to the source PDF file.
            output_dir: Directory the Markdown file should be written to.
                Created if it doesn't already exist.

        Returns:
            str: Path to the written Markdown file.

        Raises:
            FileNotFoundError: If `pdf_path` does not exist.
            RuntimeError: If the PDF cannot be parsed/converted.
            OSError: If the Markdown file cannot be written.
        """

        file_path = Path(pdf_path)
        if not file_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        try:
            markdown_data = pymupdf4llm.to_markdown(str(file_path))
        except Exception as e:
            raise RuntimeError(f"Failed to convert PDF to markdown: {pdf_path}") from e

        markdown_file = output_path / f"{file_path.stem}.md"
        try:
            markdown_file.write_text(
                markdown_data,
                encoding=self.encoding
            )
        except OSError as e:
            raise OSError(f"Failed to write markdown file: {markdown_file}") from e

        return str(markdown_file)


    def convertDirectory(self, input_dir, output_dir):
        """Convert all PDF files in a directory to Markdown files.

        Files that fail to convert are skipped rather than aborting the
        whole batch; their errors are collected and returned alongside
        the successfully converted files.

        Args:
            input_dir: Directory to search for PDF files (non-recursive).
            output_dir: Directory the Markdown files should be written to.

        Returns:
            tuple[list[str], list[tuple[str, Exception]]]: A list of paths
            to the written Markdown files, and a list of (pdf_path, error)
            pairs for files that failed to convert.

        Raises:
            FileNotFoundError: If `input_dir` does not exist.
        """

        input_path = Path(input_dir)
        if not input_path.exists():
            raise FileNotFoundError(f"Input directory not found: {input_dir}")

        markdown_files = []
        errors = []

        for file_path in input_path.glob('*.pdf'):
            try:
                markdown_file = self.convertToMarkdown(str(file_path), output_dir)
                markdown_files.append(markdown_file)
            except (RuntimeError, OSError) as e:
                errors.append((str(file_path), e))

        return markdown_files, errors


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[2]

    input_dir = repo_root/"data"/"raw_pdf"
    output_dir = repo_root/"data"/"markdown"

    converter = PDFToMarkdownConverter()
    success, errors = converter.convertDirectory(str(input_dir), str(output_dir))
    print(f"Successfully converted {len(success)} files")

    for markdown_file in success:
        print(f" - {markdown_file}")