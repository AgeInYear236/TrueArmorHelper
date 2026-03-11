import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageDraw, ImageTk
import os
import shutil

class SpriteSplitterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("True Armor Helper")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        root.wm_iconbitmap("icon.ico") 
        root.iconbitmap(default='icon.ico')
        
        # Set icon
        self.set_icon()
        
        self.input_file = None
        self.output_basename = None
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        
        style = ttk.Style()
        style.configure("TButton", padding=6, relief="flat", background="#4CAF50")
        
        title_label = ttk.Label(root, text="True Armor Helper", font=("Arial", 18, "bold"))
        title_label.pack(pady=10)
        
        file_frame = ttk.LabelFrame(root, text="File Selection", padding=10)
        file_frame.pack(pady=10, padx=20, fill="x")
        
        self.file_label = ttk.Label(file_frame, text="No file selected", foreground="gray")
        self.file_label.pack(side="left", padx=5)
        
        ttk.Button(file_frame, text="Select sprite.png", 
                  command=self.select_file).pack(side="right", padx=5)
        
        # Info frame
        info_frame = ttk.LabelFrame(root, text="Information", padding=10)
        info_frame.pack(pady=10, padx=20, fill="x")
        
        info_text = """Expected format: sprite.png 128x80
        
Files will be saved in 'output' folder next to the script:
• output/name_Head.png (40x1120) - head
• output/name_Legs.png (40x1120) - boots
• output/name_Body.png (360x224) - body
• output/name_Bodyparts/ - folder with individual body parts"""
        
        info_label = ttk.Label(info_frame, text=info_text, justify="left")
        info_label.pack()
        
        progress_frame = ttk.LabelFrame(root, text="Progress", padding=10)
        progress_frame.pack(pady=10, padx=20, fill="x")
        
        self.progress = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress.pack(fill="x")
        
        self.status_label = ttk.Label(progress_frame, text="Ready")
        self.status_label.pack(pady=5)
        
        self.process_btn = ttk.Button(root, text="SPLIT", command=self.process,
                                      state="disabled")
        self.process_btn.pack(pady=20)
        
        log_frame = ttk.LabelFrame(root, text="Log", padding=10)
        log_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        self.log_text = tk.Text(log_frame, height=8, width=70, state="disabled")
        self.log_text.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(log_frame, orient="vertical", command=self.log_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.log_text.configure(yscrollcommand=scrollbar.set)
    
    def set_icon(self):
        """Set application icon"""
        try:
            icon_path = os.path.join(self.script_dir, "icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
            else:
                self.create_default_icon()
        except Exception as e:
            print(f"Could not set icon: {e}")
    
    def create_default_icon(self):
        """Create a default icon programmatically"""
        icon_image = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(icon_image)
        
        draw.rectangle([4, 4, 60, 60], fill=(50, 50, 50, 255), outline=(100, 200, 255, 255), width=2)
        
        draw.line([4, 24, 60, 24], fill=(100, 200, 255, 100), width=1)
        draw.line([4, 44, 60, 44], fill=(100, 200, 255, 100), width=1)
        draw.line([24, 4, 24, 60], fill=(100, 200, 255, 100), width=1)
        draw.line([44, 4, 44, 60], fill=(100, 200, 255, 100), width=1)
        
        draw.rectangle([8, 8, 20, 20], fill=(255, 100, 100, 255))  # red
        draw.rectangle([28, 8, 40, 20], fill=(100, 255, 100, 255))  # green
        draw.rectangle([48, 8, 56, 20], fill=(100, 100, 255, 255))  # blue
        draw.rectangle([8, 28, 20, 40], fill=(255, 255, 100, 255))  # yellow
        draw.rectangle([28, 28, 40, 40], fill=(255, 100, 255, 255))  # magenta
        draw.rectangle([48, 28, 56, 40], fill=(100, 255, 255, 255))  # cyan
        
        icon_photo = ImageTk.PhotoImage(icon_image)
        self.root.iconphoto(True, icon_photo)
        self.icon_image = icon_photo
    
    def log(self, message):
        """Add message to log window"""
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")
        self.root.update()
    
    def select_file(self):
        """Open file dialog to select input sprite"""
        filename = filedialog.askopenfilename(
            title="Select sprite sheet",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        
        if filename:
            self.input_file = filename
            basename = os.path.splitext(os.path.basename(filename))[0]
            self.output_basename = basename
            self.file_label.config(text=f"Selected: {os.path.basename(filename)}", 
                                  foreground="black")
            self.process_btn.config(state="normal")
            self.log(f"✓ Selected file: {filename}")
    
    def setup_output_dir(self):
        """Create output directory if it doesn't exist"""
        output_dir = os.path.join(self.script_dir, "output")
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            self.log(f"✓ Created output directory: {output_dir}")
        return output_dir
    
    def process_head(self, img, output_dir, basename):
        """Process head part (first script)"""
        self.log("  Processing head...")
        
        # Crop fragment (1,19) to (20,46) - size 20x28
        fragment = img.crop((1, 19, 21, 47))
        resized = fragment.resize((40, 56), Image.Resampling.NEAREST)
        
        # Create final image 40x1120
        final = Image.new('RGBA', (40, 1120), (0, 0, 0, 0))
        
        # Fill with vertical repeats (20 copies of 56 pixels)
        for i in range(20):  # i from 0 to 19, corresponding to copies 1-20
            y_position = i * 56 + 2  # all copies shifted 2 pixels down
            
            # Additional shifts
            if i + 1 in [8, 9, 10, 11, 12, 15, 16, 17, 19, 20]:
                y_position -= 2
            if i + 1 in [12, 19, 20]:
                y_position += 2
            
            final.paste(resized, (0, y_position))
        
        output_path = os.path.join(output_dir, f"{basename}_Head.png")
        final.save(output_path)
        self.log(f"  ✓ Head saved: {output_path}")
        return output_path
    
    def process_legs(self, img, output_dir, basename):
        """Process boots part (second script)"""
        self.log("  Processing boots...")
        
        # Zone coordinates
        zones = {
            "LEFT": (100, 19, 109, 28),      # left boot 9x9
            "RIGHT": (110, 19, 119, 28),     # right boot 9x9
            "MOVE": (66, 19, 82, 28),        # movement 16x9
            1: (83, 19, 99, 28),      # 16x9
            2: (66, 29, 82, 38),      # 16x9
            3: (83, 29, 99, 38),      # 16x9
            4: (66, 39, 82, 48),      # 16x9
            5: (83, 39, 99, 48),      # 16x9
            6: (66, 49, 82, 58),      # 16x9
            7: (83, 49, 99, 58),      # 16x9
            8: (66, 59, 82, 68),      # 16x9
            9: (83, 59, 99, 68),      # 16x9
            10: (100, 29, 116, 38),   # 16x9
        }
        
        # Placement sequence
        sequence = [
            10, 10, 10, 10, 10,      # five times zone 10
            "MOVE",                   # movement
            "LEFT",                   # left
            2, 4, 6, 8, 10,          # even
            "RIGHT",                  # right
            1, 3, 5, 7, 9, 9, 10     # odd + extra 9 and 10
        ]
        
        def get_scaled_zone(zone_key):
            """Get zone scaled by 2x with NEAREST neighbor"""
            coords = zones[zone_key]
            fragment = img.crop(coords)
            return fragment.resize((fragment.width * 2, fragment.height * 2), 
                                  Image.Resampling.NEAREST)
        
        # Preload all scaled zones
        scaled_zones = {}
        for key in zones:
            scaled_zones[key] = get_scaled_zone(key)
        
        # Create final image
        final = Image.new('RGBA', (40, 1120), (0, 0, 0, 0))
        y_position = 38  # initial offset
        
        for i, key in enumerate(sequence):
            zone = scaled_zones[key]
            base_x = (40 - zone.width) // 2  # center position
            
            # Horizontal shifts
            if key == "LEFT" or key == "RIGHT":
                x_position = base_x + 1  # shift 1 pixel right
            elif key == "MOVE":
                x_position = base_x + 2  # shift 2 pixels right
            else:
                x_position = base_x  # no shift
            
            final.paste(zone, (x_position, y_position))
            y_position += zone.height
            
            # Add 38 pixel gap after each zone (except last)
            if i < len(sequence) - 1:
                y_position += 38
        
        output_path = os.path.join(output_dir, f"{basename}_Legs.png")
        final.save(output_path)
        self.log(f"  ✓ Boots saved: {output_path}")
        return output_path
    
    def process_body(self, img, output_dir, basename):
        """Process body part (third script)"""
        self.log("  Processing body...")
        
        # Zone coordinates
        zones = {
            "M": (23, 19, 43, 47),
            "F": (44, 19, 64, 47),
            "M_JUMP": (23, 48, 43, 76),
            "F_JUMP": (44, 48, 64, 76),
            "1": (1, 1, 13, 17),
            "2": (14, 1, 26, 17),
            "3": (27, 1, 43, 17),
            "4": (44, 1, 61, 17),
            "5": (62, 1, 78, 17),
            "LEFT_HAND": (79, 1, 92, 12),
            "RIGHT_HAND": (94, 1, 106, 12),
            "BACK_HAND": (18, 67, 21, 75),
            "SHOULDER": (6, 70, 14, 75),
            "PART1": (88, 6, 89, 8),
            "PART2": (87, 5, 89, 9),
            "PART3": (86, 4, 89, 9),
            "PART4": (85, 4, 89, 9),
        }
        
        def get_scaled_zone(zone_key):
            """Get zone scaled by 2x with NEAREST neighbor"""
            coords = zones[zone_key]
            fragment = img.crop(coords)
            return fragment.resize((fragment.width * 2, fragment.height * 2), 
                                  Image.Resampling.NEAREST)
        
        # Preload all scaled zones
        scaled_zones = {}
        for key in zones:
            scaled_zones[key] = get_scaled_zone(key)
        
        # Manual placement positions (x, y)
        positions = [
            ("M", 0, 0),
            ("M_JUMP", 42, 0),
            ("1", 80, 18),
            ("2", 120, 10),
            ("3", 164, 10),
            ("4", 204, 16),
            ("5", 245, 18),
            ("SHOULDER", 6, 80),
            ("2", 80, 66),
            ("LEFT_HAND", 120, 80),
            ("LEFT_HAND", 158, 80),
            ("LEFT_HAND", 202, 80),
            ("LEFT_HAND", 244, 80),
            ("F", 0, 112),
            ("F_JUMP", 42, 112),
            ("PART2", 108, 148),
            ("PART3", 148, 142),
            ("PART2", 188, 148),
            ("SHOULDER", 6, 192),
            ("BACK_HAND", 106, 184),
            ("PART3", 148, 198),
            ("PART4", 188, 198),
            ("PART2", 228, 200),
            ("PART1", 268, 202),
        ]
        
        # Create final image 360x224
        final = Image.new('RGBA', (360, 224), (0, 0, 0, 0))
        
        # Place all zones at specified coordinates
        for zone_name, x, y in positions:
            zone = scaled_zones[zone_name]
            final.paste(zone, (x, y))
        
        output_path = os.path.join(output_dir, f"{basename}_Body.png")
        final.save(output_path)
        self.log(f"  Body saved: {output_path}")
        return output_path
    
    def process_body_parts(self, img, output_dir, basename):
        """Save individual body parts (fourth script)"""
        self.log("  Saving individual body parts...")
        
        # Zone coordinates
        zones = {
            "M": (23, 19, 43, 47),
            "F": (44, 19, 64, 47),
            "M_JUMP": (23, 48, 43, 76),
            "F_JUMP": (44, 48, 64, 76),
            "1": (1, 1, 13, 17),
            "2": (14, 1, 26, 17),
            "3": (27, 1, 43, 17),
            "4": (44, 1, 61, 17),
            "5": (62, 1, 78, 17),
            "LEFT_HAND": (79, 1, 92, 12),
            "RIGHT_HAND": (94, 1, 106, 12),
            "BACK_HAND": (36, 56, 40, 65),
            "SHOULDER": (26, 31, 32, 35),
            "PART1": (88, 6, 89, 8),
            "PART2": (87, 5, 89, 9),
            "PART3": (86, 4, 89, 9),
            "PART4": (85, 4, 89, 9),
        }
        
        # Create output folder for parts
        parts_dir = os.path.join(output_dir, f"{basename}_Bodyparts")
        if os.path.exists(parts_dir):
            shutil.rmtree(parts_dir)
        os.makedirs(parts_dir)
        
        # Save each zone scaled by 2x
        for name, coords in zones.items():
            fragment = img.crop(coords)
            scaled = fragment.resize((fragment.width * 2, fragment.height * 2), 
                                     Image.Resampling.NEAREST)
            scaled.save(os.path.join(parts_dir, f"{name}.png"))
        
        self.log(f"  Body parts saved to: {parts_dir}")
        return parts_dir
    
    def process(self):
        """Main processing function"""
        if not self.input_file:
            messagebox.showerror("Error", "Select a file first")
            return
        
        try:
            self.progress.start()
            self.status_label.config(text="Processing...")
            self.process_btn.config(state="disabled")
            
            # Open image
            self.log("\n" + "="*50)
            self.log(f"Starting processing: {self.input_file}")
            img = Image.open(self.input_file)
            self.log(f"Image size: {img.width}x{img.height}")
            
            # Create output directory
            output_dir = self.setup_output_dir()
            basename = self.output_basename
            
            # Run all processors
            self.process_head(img, output_dir, basename)
            self.process_legs(img, output_dir, basename)
            self.process_body(img, output_dir, basename)
            self.process_body_parts(img, output_dir, basename)
            
            self.log("="*50)
            self.log("ALL DONE!")
            
            self.status_label.config(text="Done!")
            messagebox.showinfo("Success", f"All files created in:\n{output_dir}")
            
        except Exception as e:
            self.log(f"ERROR: {str(e)}")
            self.status_label.config(text="Error!")
            messagebox.showerror("Error", str(e))
        finally:
            self.progress.stop()
            self.process_btn.config(state="normal")

if __name__ == "__main__":
    root = tk.Tk()
    app = SpriteSplitterGUI(root)
    root.mainloop()