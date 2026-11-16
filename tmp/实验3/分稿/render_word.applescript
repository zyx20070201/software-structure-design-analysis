on run argv
    tell application "Microsoft Word"
        repeat with idx from 1 to count of argv by 2
            set sourcePath to item idx of argv
            set pdfPath to item (idx + 1) of argv
            open file name sourcePath read only true add to recent files false
            set reportDocument to active document
            save as reportDocument file name pdfPath file format format PDF add to recent files false
            close reportDocument saving do not save changes
        end repeat
    end tell
end run
