import streamlit as st
import os
import glob
import pandas as pd
import shutil
import random

# Configuration
INPUT_DIR = 'images'
OUTPUT_BASE_DIR = 'labeled_images'
LABELS_CSV = 'labels.csv'

# Define labels and their corresponding subdirectories
LABELS = {
    "Eye Contact": "eye_contact",
    "Looking Away": "looking_away"
}

# Ensure output directories exist
for sub_dir in LABELS.values():
    os.makedirs(os.path.join(OUTPUT_BASE_DIR, sub_dir), exist_ok=True)

def get_image_files():
    """Retrieve all image files from the input directory."""
    supported_extensions = ('.jpg', '.jpeg', '.png')
    image_files = []
    if os.path.exists(INPUT_DIR):
        for file in os.listdir(INPUT_DIR):
            if file.lower().endswith(supported_extensions):
                image_files.append(os.path.join(INPUT_DIR, file))
    return sorted(image_files)

def save_label_and_move(image_path, label_text):
    """Save the label to CSV and move the image to the labeled directory if applicable."""
    if not os.path.exists(image_path):
        st.toast("⚠️ This image was already processed. Moving to the next one.")
        return

    image_name = os.path.basename(image_path)
    
    # 1. Save to CSV
    # If file doesn't exist, create it with header, else append
    df = pd.DataFrame({'image_name': [image_name], 'label': [label_text]})
    if not os.path.exists(LABELS_CSV):
        df.to_csv(LABELS_CSV, index=False)
    else:
        df.to_csv(LABELS_CSV, mode='a', header=False, index=False)
        
    # 2. Move file if it's not 'I Don't Know'
    if label_text != "I Don't Know":
        label_dir_name = LABELS[label_text]
        dest_path = os.path.join(OUTPUT_BASE_DIR, label_dir_name, image_name)
        try:
            shutil.move(image_path, dest_path)
        except Exception as e:
            st.error(f"Error moving file: {e}")

def main():
    st.set_page_config(page_title="Data Labeling Tool", layout="centered")
    
    st.title("Data Labeling Tool")
    
    # Get remaining images
    images = get_image_files()
    
    if not images:
        st.success("🎉 All images have been labeled! Great job!")
        st.balloons()
        return

    # Count how many have been successfully labeled
    df_labels = None
    try:
        if os.path.exists(LABELS_CSV):
            df_labels = pd.read_csv(LABELS_CSV)
            labeled_image_names = df_labels['image_name'].tolist()
            
            # Valid labeled count (excluding 'I Don't Know')
            df_valid_labels = df_labels[df_labels['label'] != "I Don't Know"]
            labeled_count = len(df_valid_labels)
        else:
            labeled_image_names = []
            labeled_count = 0
    except Exception as e:
        st.error(f"Error reading labels CSV: {e}")
        labeled_image_names = []
        labeled_count = 0
        
    # Get all images currently in the INPUT_DIR (including 'I Don't Know' images that stayed)
    all_current_images = images # images is get_image_files() result
    
    # Total project size = images still in the folder + images successfully moved
    total_count = len(all_current_images) + labeled_count
        
    # Filter out images that are already in the CSV (so we don't show "I Don't Know" again)
    images_to_review = [img for img in all_current_images if os.path.basename(img) not in labeled_image_names]
    
    if not images_to_review:
        if not all_current_images:
            st.success("🎉 All available images have been reviewed! Great job!")
            st.balloons()
            return
        else:
            st.info("🔄 Cycling through images marked as 'I Don't Know'...")
            last_seen_idx = {}
            if df_labels is not None and not df_labels.empty:
                for idx, row in df_labels.iloc[::-1].iterrows():
                    img_name = row['image_name']
                    if img_name not in last_seen_idx:
                        last_seen_idx[img_name] = idx
                        
            images_to_review = sorted(all_current_images, key=lambda x: last_seen_idx.get(os.path.basename(x), -1))
    
    # Display progress
    st.progress(labeled_count / total_count if total_count > 0 else 0)
    st.write(f"**Progress:** {labeled_count} / {total_count} images labeled (ignored items do not increase the progress).")
    
    # Load the next image to label
    # To prevent multiple users from looking at the exact same image at the same time,
    # we assign a random available image to the user's session.
    if 'current_image' not in st.session_state or st.session_state.current_image not in images_to_review:
        st.session_state.current_image = random.choice(images_to_review)
        
    current_image_path = st.session_state.current_image
        
    # Display the image
    st.image(current_image_path, use_container_width=True)
    
    st.write("### Select a Label:")
    
    # Create columns for buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("👁️ Eye Contact", use_container_width=True):
            save_label_and_move(current_image_path, "Eye Contact")
            st.rerun()
            
    with col2:
        if st.button("👀 Looking Away", use_container_width=True):
            save_label_and_move(current_image_path, "Looking Away")
            st.rerun()
            
    with col3:
        if st.button("🤷 I Don't Know", use_container_width=True):
            save_label_and_move(current_image_path, "I Don't Know")
            st.rerun()

if __name__ == "__main__":
    main()
