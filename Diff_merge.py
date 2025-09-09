import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import difflib
import os
import copy

class PerfectAlignedDiffTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Perfectly Aligned File Diff Tool")
        self.root.geometry("1400x900")
        
        # Variables
        self.file1_path = tk.StringVar()
        self.file2_path = tk.StringVar()
        self.file1_original = []
        self.file2_original = []
        self.file1_current = []
        self.file2_current = []
        self.aligned_rows = []  # Each item has both file1 and file2 data
        self.filter_mode = tk.StringVar(value="all")
        self.selected_line_data = None
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # File selection frame
        self.create_file_selection_frame(main_frame)
        
        # Filter and control frame
        self.create_control_frame(main_frame)
        
        # Main comparison frame with synchronized scrolling
        self.create_comparison_frame(main_frame)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Select two files to compare")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
    def create_file_selection_frame(self, parent):
        file_frame = ttk.LabelFrame(parent, text="File Selection", padding="5")
        file_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        # File 1 selection
        ttk.Label(file_frame, text="File 1:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        ttk.Entry(file_frame, textvariable=self.file1_path, state="readonly").grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(file_frame, text="Browse", command=lambda: self.browse_file(1)).grid(row=0, column=2)
        
        # File 2 selection
        ttk.Label(file_frame, text="File 2:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5), pady=(5, 0))
        ttk.Entry(file_frame, textvariable=self.file2_path, state="readonly").grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 5), pady=(5, 0))
        ttk.Button(file_frame, text="Browse", command=lambda: self.browse_file(2)).grid(row=1, column=2, pady=(5, 0))
        
        # Compare button
        ttk.Button(file_frame, text="Compare Files", command=self.compare_files, 
                  style="Accent.TButton").grid(row=2, column=0, columnspan=3, pady=(10, 0))
        
    def create_control_frame(self, parent):
        control_frame = ttk.LabelFrame(parent, text="Controls", padding="5")
        control_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Left side - Filter options
        filter_frame = ttk.Frame(control_frame)
        filter_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        ttk.Label(filter_frame, text="Show:", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        
        filter_options = [
            ("All Changes", "all"),
            ("Added Only", "added"), 
            ("Deleted Only", "deleted"),
            ("Modified Only", "modified")
        ]
        
        for text, value in filter_options:
            ttk.Radiobutton(filter_frame, text=text, variable=self.filter_mode, 
                           value=value, command=self.apply_filter).pack(side=tk.LEFT, padx=(0, 10))
        
        # Middle - Line movement controls
        movement_frame = ttk.Frame(control_frame)
        movement_frame.pack(side=tk.LEFT, padx=(20, 20))
        
        ttk.Label(movement_frame, text="Line Movement:", font=("Arial", 9, "bold")).pack(side=tk.TOP)
        button_frame = ttk.Frame(movement_frame)
        button_frame.pack(side=tk.TOP, pady=(5, 0))
        
        ttk.Button(button_frame, text="← Move to File 1", command=self.move_to_file1).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Move to File 2 →", command=self.move_to_file2).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Reset All", command=self.reset_changes).pack(side=tk.LEFT)
        
        # Right side - Save options
        save_frame = ttk.Frame(control_frame)
        save_frame.pack(side=tk.RIGHT)
        
        ttk.Label(save_frame, text="Save Options:", font=("Arial", 9, "bold")).pack(side=tk.TOP)
        save_buttons = ttk.Frame(save_frame)
        save_buttons.pack(side=tk.TOP, pady=(5, 0))
        
        ttk.Button(save_buttons, text="Save File 1", command=lambda: self.save_file(1)).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(save_buttons, text="Save File 2", command=lambda: self.save_file(2)).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(save_buttons, text="Save Both", command=self.save_both_files).pack(side=tk.LEFT)
        
    def create_comparison_frame(self, parent):
        comparison_frame = ttk.LabelFrame(parent, text="File Comparison - Perfectly Aligned", padding="5")
        comparison_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        parent.rowconfigure(2, weight=1)
        
        # Create container for text widgets and scrollbar
        container = ttk.Frame(comparison_frame)
        container.pack(fill=tk.BOTH, expand=True)
        
        # Configure container grid
        container.columnconfigure(0, weight=1)
        container.columnconfigure(1, weight=1)
        container.rowconfigure(0, weight=1)
        
        # Left side - File 1
        file1_frame = ttk.LabelFrame(container, text="File 1 (Click line to select)")
        file1_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        file1_frame.rowconfigure(0, weight=1)
        file1_frame.columnconfigure(0, weight=1)
        
        self.file1_text = tk.Text(file1_frame, wrap=tk.NONE, width=50, height=25, 
                                 font=("Courier New", 10), cursor="hand2")
        self.file1_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Right side - File 2
        file2_frame = ttk.LabelFrame(container, text="File 2 (Click line to select)")
        file2_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        file2_frame.rowconfigure(0, weight=1)
        file2_frame.columnconfigure(0, weight=1)
        
        self.file2_text = tk.Text(file2_frame, wrap=tk.NONE, width=50, height=25, 
                                 font=("Courier New", 10), cursor="hand2")
        self.file2_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Single synchronized scrollbar
        scrollbar = ttk.Scrollbar(container, orient=tk.VERTICAL)
        scrollbar.grid(row=0, column=2, sticky=(tk.N, tk.S), padx=(5, 0))
        
        # Configure perfect synchronization
        def sync_scroll(*args):
            self.file1_text.yview(*args)
            self.file2_text.yview(*args)
        
        def on_scroll(*args):
            scrollbar.set(*args)
            # When one scrolls, update both to same position
            if args:
                pos = args[0]
                self.file1_text.yview_moveto(pos)
                self.file2_text.yview_moveto(pos)
        
        scrollbar.config(command=sync_scroll)
        self.file1_text.config(yscrollcommand=on_scroll)
        self.file2_text.config(yscrollcommand=on_scroll)
        
        # Bind mouse events for line selection
        self.file1_text.bind("<Button-1>", lambda e: self.on_line_click(e, 1))
        self.file2_text.bind("<Button-1>", lambda e: self.on_line_click(e, 2))
        
        # Configure text tags
        self.configure_text_tags()
        
    def configure_text_tags(self):
        # Configure tags for different types of changes
        for text_widget in [self.file1_text, self.file2_text]:
            text_widget.tag_configure("added", background="#d4edda", foreground="#155724")
            text_widget.tag_configure("deleted", background="#f8d7da", foreground="#721c24") 
            text_widget.tag_configure("modified", background="#fff3cd", foreground="#856404")
            text_widget.tag_configure("selected", background="#007acc", foreground="white")
            text_widget.tag_configure("empty_space", background="#f5f5f5", foreground="#999999")
            
    def browse_file(self, file_num):
        filename = filedialog.askopenfilename(
            title=f"Select File {file_num}",
            filetypes=[("Text files", "*.txt"), ("Python files", "*.py"), ("All files", "*.*")]
        )
        if filename:
            if file_num == 1:
                self.file1_path.set(filename)
                self.status_var.set(f"File 1 selected: {os.path.basename(filename)}")
            else:
                self.file2_path.set(filename)
                self.status_var.set(f"File 2 selected: {os.path.basename(filename)}")
                
    def load_file_content(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                lines = file.readlines()
                return lines
        except UnicodeDecodeError:
            try:
                with open(filepath, 'r', encoding='latin-1') as file:
                    lines = file.readlines()
                    return lines
            except Exception as e:
                messagebox.showerror("Error", f"Could not read file: {str(e)}")
                return []
        except Exception as e:
            messagebox.showerror("Error", f"Could not read file: {str(e)}")
            return []
            
    def compare_files(self):
        if not self.file1_path.get() or not self.file2_path.get():
            messagebox.showwarning("Warning", "Please select both files before comparing.")
            return
            
        try:
            self.status_var.set("Loading and comparing files...")
            self.root.update()
            
            # Load file contents
            self.file1_original = self.load_file_content(self.file1_path.get())
            self.file2_original = self.load_file_content(self.file2_path.get())
            
            if not self.file1_original and not self.file2_original:
                self.status_var.set("Error: Both files are empty or could not be read")
                return
            
            # Initialize current content (modifiable copies)
            self.file1_current = copy.deepcopy(self.file1_original)
            self.file2_current = copy.deepcopy(self.file2_original)
            
            # Generate perfectly aligned rows
            self.create_aligned_diff()
            
            # Display with current filter
            self.apply_filter()
            
            # Update status
            self.status_var.set(f"Comparison complete - {len(self.aligned_rows)} aligned rows generated")
            
        except Exception as e:
            error_msg = f"Error comparing files: {str(e)}"
            messagebox.showerror("Error", error_msg)
            self.status_var.set("Error occurred during comparison")
            
    def create_aligned_diff(self):
        """Create perfectly aligned rows - this is the key function"""
        self.aligned_rows = []
        
        matcher = difflib.SequenceMatcher(None, self.file1_current, self.file2_current)
        
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            
            if tag == 'equal':
                # Lines are identical - create aligned pairs
                for k in range(i1, i2):
                    j_idx = j1 + (k - i1)
                    self.aligned_rows.append({
                        'type': 'equal',
                        'file1_content': self.file1_current[k].rstrip('\n'),
                        'file1_line_num': k + 1,
                        'file2_content': self.file2_current[j_idx].rstrip('\n'),
                        'file2_line_num': j_idx + 1,
                        'file1_original_line': self.file1_current[k],
                        'file2_original_line': self.file2_current[j_idx]
                    })
            
            elif tag == 'delete':
                # Lines exist only in file1 - create rows with empty file2
                for k in range(i1, i2):
                    self.aligned_rows.append({
                        'type': 'deleted',
                        'file1_content': self.file1_current[k].rstrip('\n'),
                        'file1_line_num': k + 1,
                        'file2_content': '',  # Empty for alignment
                        'file2_line_num': None,
                        'file1_original_line': self.file1_current[k],
                        'file2_original_line': None
                    })
            
            elif tag == 'insert':
                # Lines exist only in file2 - create rows with empty file1
                for k in range(j1, j2):
                    self.aligned_rows.append({
                        'type': 'added',
                        'file1_content': '',  # Empty for alignment
                        'file1_line_num': None,
                        'file2_content': self.file2_current[k].rstrip('\n'),
                        'file2_line_num': k + 1,
                        'file1_original_line': None,
                        'file2_original_line': self.file2_current[k]
                    })
            
            elif tag == 'replace':
                # Lines are different - need to align them carefully
                len1 = i2 - i1
                len2 = j2 - j1
                max_len = max(len1, len2)
                
                for k in range(max_len):
                    file1_content = ''
                    file1_line_num = None
                    file1_original = None
                    file2_content = ''
                    file2_line_num = None
                    file2_original = None
                    
                    if k < len1:  # File1 has content at this position
                        file1_idx = i1 + k
                        file1_content = self.file1_current[file1_idx].rstrip('\n')
                        file1_line_num = file1_idx + 1
                        file1_original = self.file1_current[file1_idx]
                    
                    if k < len2:  # File2 has content at this position
                        file2_idx = j1 + k
                        file2_content = self.file2_current[file2_idx].rstrip('\n')
                        file2_line_num = file2_idx + 1
                        file2_original = self.file2_current[file2_idx]
                    
                    self.aligned_rows.append({
                        'type': 'modified',
                        'file1_content': file1_content,
                        'file1_line_num': file1_line_num,
                        'file2_content': file2_content,
                        'file2_line_num': file2_line_num,
                        'file1_original_line': file1_original,
                        'file2_original_line': file2_original
                    })
        
        print(f"Generated {len(self.aligned_rows)} perfectly aligned rows")
        
    def apply_filter(self):
        """Display the aligned rows with filtering - guaranteed perfect alignment"""
        if not self.aligned_rows:
            return
            
        # Clear text widgets
        self.file1_text.delete(1.0, tk.END)
        self.file2_text.delete(1.0, tk.END)
        
        filter_mode = self.filter_mode.get()
        displayed_rows = 0
        
        # Process each aligned row
        for row in self.aligned_rows:
            # Apply filter
            if filter_mode != "all" and filter_mode != row['type']:
                continue
                
            displayed_rows += 1
            
            # === FILE 1 SIDE ===
            if row['file1_content']:  # Has real content
                line_num = row['file1_line_num'] if row['file1_line_num'] else ""
                line_text = f"{line_num:>4}: {row['file1_content']}\n"
                
                start_pos = self.file1_text.index(tk.END + "-1c linestart")
                self.file1_text.insert(tk.END, line_text)
                end_pos = self.file1_text.index(tk.END + "-1c lineend")
                
                # Apply styling
                if row['type'] == 'deleted':
                    self.file1_text.tag_add("deleted", start_pos, end_pos)
                elif row['type'] == 'modified':
                    self.file1_text.tag_add("modified", start_pos, end_pos)
            else:  # Empty space for alignment
                line_text = f"    : \n"
                start_pos = self.file1_text.index(tk.END + "-1c linestart")
                self.file1_text.insert(tk.END, line_text)
                end_pos = self.file1_text.index(tk.END + "-1c lineend")
                self.file1_text.tag_add("empty_space", start_pos, end_pos)
            
            # === FILE 2 SIDE (EXACT SAME ROW) ===
            if row['file2_content']:  # Has real content
                line_num = row['file2_line_num'] if row['file2_line_num'] else ""
                line_text = f"{line_num:>4}: {row['file2_content']}\n"
                
                start_pos = self.file2_text.index(tk.END + "-1c linestart")
                self.file2_text.insert(tk.END, line_text)
                end_pos = self.file2_text.index(tk.END + "-1c lineend")
                
                # Apply styling
                if row['type'] == 'added':
                    self.file2_text.tag_add("added", start_pos, end_pos)
                elif row['type'] == 'modified':
                    self.file2_text.tag_add("modified", start_pos, end_pos)
            else:  # Empty space for alignment
                line_text = f"    : \n"
                start_pos = self.file2_text.index(tk.END + "-1c linestart")
                self.file2_text.insert(tk.END, line_text)
                end_pos = self.file2_text.index(tk.END + "-1c lineend")
                self.file2_text.tag_add("empty_space", start_pos, end_pos)
        
        # Verify alignment
        file1_lines = int(self.file1_text.index(tk.END).split('.')[0]) - 1
        file2_lines = int(self.file2_text.index(tk.END).split('.')[0]) - 1
        
        if file1_lines == file2_lines:
            self.status_var.set(f"✅ Perfect alignment: {displayed_rows} rows displayed, both widgets have {file1_lines} lines")
        else:
            self.status_var.set(f"❌ Alignment error: File1 has {file1_lines} lines, File2 has {file2_lines} lines")
        
        # Ensure both start at the top
        self.file1_text.see("1.0")
        self.file2_text.see("1.0")
        
    def on_line_click(self, event, file_num):
        """Handle line selection for movement"""
        widget = event.widget
        
        # Clear previous selections
        self.file1_text.tag_remove("selected", 1.0, tk.END)
        self.file2_text.tag_remove("selected", 1.0, tk.END)
        
        # Get clicked line
        line_index = widget.index(f"@{event.x},{event.y}").split('.')[0]
        line_start = f"{line_index}.0"
        line_end = f"{line_index}.end"
        
        # Get line content
        line_content = widget.get(line_start, line_end)
        
        if line_content.strip() and ': ' in line_content:
            # Highlight selected line
            widget.tag_add("selected", line_start, line_end)
            
            # Extract actual line content (remove line number prefix)
            parts = line_content.split(': ', 1)
            if len(parts) >= 2:
                actual_content = parts[1]
                if actual_content.strip():  # Only if there's actual content
                    # Find the corresponding aligned row
                    visual_line_num = int(line_index) - 1
                    
                    # Apply same filter to find the actual row
                    filter_mode = self.filter_mode.get()
                    current_display_line = 0
                    
                    for row in self.aligned_rows:
                        if filter_mode != "all" and filter_mode != row['type']:
                            continue
                        
                        if current_display_line == visual_line_num:
                            # Found the corresponding row
                            if file_num == 1 and row['file1_original_line']:
                                self.selected_line_data = {
                                    'file_num': file_num,
                                    'content': line_content,
                                    'actual_content': row['file1_original_line'],
                                    'row_data': row
                                }
                                self.status_var.set(f"Selected line from File {file_num}: {actual_content[:50]}...")
                                return
                            elif file_num == 2 and row['file2_original_line']:
                                self.selected_line_data = {
                                    'file_num': file_num,
                                    'content': line_content,
                                    'actual_content': row['file2_original_line'],
                                    'row_data': row
                                }
                                self.status_var.set(f"Selected line from File {file_num}: {actual_content[:50]}...")
                                return
                        
                        current_display_line += 1
                    
                    self.status_var.set("Could not find corresponding row data")
                else:
                    self.status_var.set("Cannot select empty line")
            else:
                self.status_var.set("Invalid line format")
        else:
            self.status_var.set("Please select a valid line with content")
            
    def move_to_file1(self):
        """Move selected line to file 1"""
        if not self.selected_line_data:
            messagebox.showwarning("Warning", "Please select a line first by clicking on it.")
            return
            
        if self.selected_line_data['file_num'] == 1:
            messagebox.showinfo("Info", "Line is already in File 1.")
            return
            
        try:
            content = self.selected_line_data['actual_content']
            
            # Add to file1_current if not already there
            if content not in self.file1_current:
                self.file1_current.append(content)
            
            # Remove from file2_current
            if content in self.file2_current:
                self.file2_current.remove(content)
            
            # Regenerate alignment and refresh display
            self.create_aligned_diff()
            self.apply_filter()
            
            self.status_var.set("Line moved to File 1")
            messagebox.showinfo("Success", "Line successfully moved to File 1")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error moving line: {str(e)}")
            
    def move_to_file2(self):
        """Move selected line to file 2"""
        if not self.selected_line_data:
            messagebox.showwarning("Warning", "Please select a line first by clicking on it.")
            return
            
        if self.selected_line_data['file_num'] == 2:
            messagebox.showinfo("Info", "Line is already in File 2.")
            return
            
        try:
            content = self.selected_line_data['actual_content']
            
            # Add to file2_current if not already there
            if content not in self.file2_current:
                self.file2_current.append(content)
            
            # Remove from file1_current
            if content in self.file1_current:
                self.file1_current.remove(content)
            
            # Regenerate alignment and refresh display
            self.create_aligned_diff()
            self.apply_filter()
            
            self.status_var.set("Line moved to File 2")
            messagebox.showinfo("Success", "Line successfully moved to File 2")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error moving line: {str(e)}")
            
    def reset_changes(self):
        """Reset both files to their original content"""
        if messagebox.askyesno("Confirm Reset", "This will reset both files to their original content. Continue?"):
            self.file1_current = copy.deepcopy(self.file1_original)
            self.file2_current = copy.deepcopy(self.file2_original)
            
            # Clear selection
            self.selected_line_data = None
            
            # Regenerate alignment and refresh display
            self.create_aligned_diff()
            self.apply_filter()
            
            self.status_var.set("Files reset to original content")
            
    def save_file(self, file_num):
        """Save individual file"""
        if file_num == 1:
            content = self.file1_current
            original_name = os.path.basename(self.file1_path.get()) if self.file1_path.get() else "file1.txt"
        else:
            content = self.file2_current
            original_name = os.path.basename(self.file2_path.get()) if self.file2_path.get() else "file2.txt"
        
        if not content:
            messagebox.showwarning("Warning", f"No content to save for File {file_num}.")
            return
            
        # Suggest filename
        name, ext = os.path.splitext(original_name)
        suggested_name = f"{name}_modified{ext}"
        
        filename = filedialog.asksaveasfilename(
            title=f"Save File {file_num}",
            initialvalue=suggested_name,
            defaultextension=ext,
            filetypes=[("Text files", "*.txt"), ("Python files", "*.py"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as file:
                    file.writelines(content)
                messagebox.showinfo("Success", f"File {file_num} saved as: {os.path.basename(filename)}")
                self.status_var.set(f"File {file_num} saved successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {str(e)}")
                
    def save_both_files(self):
        """Save both files"""
        if not self.file1_current and not self.file2_current:
            messagebox.showwarning("Warning", "No content to save.")
            return
            
        saved_count = 0
        
        if self.file1_current:
            try:
                self.save_file(1)
                saved_count += 1
            except:
                pass
                
        if self.file2_current:
            try:
                self.save_file(2) 
                saved_count += 1
            except:
                pass
                
        if saved_count > 0:
            self.status_var.set(f"Successfully saved {saved_count} file(s)")

def main():
    root = tk.Tk()
    
    # Configure style for better appearance
    style = ttk.Style()
    if "clam" in style.theme_names():
        style.theme_use("clam")
    
    app = PerfectAlignedDiffTool(root)
    root.mainloop()

if __name__ == "__main__":
    main()