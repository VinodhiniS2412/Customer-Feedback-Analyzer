import tkinter as tk
from tkinter import messagebox
import pandas as pd
import os
import re
from collections import Counter

FEEDBACK_FILE = "customer_feedback.csv"

def initialize_feedback_file():
    if not os.path.exists(FEEDBACK_FILE):
        pd.DataFrame(columns=["Timestamp", "Customer Name", "Feedback", "Sentiment"]).to_csv(FEEDBACK_FILE, index=False)

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\d+', '', text)
    return re.sub(r'\s+', ' ', text).strip()

def submit_feedback():
    timestamp = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
    name = name_entry.get().strip()
    feedback = feedback_entry.get("1.0", tk.END).strip()
    sentiment = sentiment_var.get()

    if not all([name, feedback, sentiment]):
        messagebox.showerror("Input Error", "Please fill in all fields.")
        return
    
    initialize_feedback_file()
        
    try:
        existing_df = pd.read_csv(FEEDBACK_FILE)
        new_df = pd.DataFrame([{"Timestamp": timestamp, "Customer Name": name, "Feedback": feedback, "Sentiment": sentiment}])
        pd.concat([existing_df, new_df], ignore_index=True).to_csv(FEEDBACK_FILE, index=False)
        messagebox.showinfo("Success", "Feedback submitted!")
        
        name_entry.delete(0, tk.END)
        feedback_entry.delete("1.0", tk.END)
        sentiment_var.set("Positive")
        
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save feedback: {e}")

def analyze_feedback():
    if not os.path.exists(FEEDBACK_FILE) or os.stat(FEEDBACK_FILE).st_size == 0:
        messagebox.showinfo("No Data", "No feedback data to analyze yet.")
        print("\n--- Feedback Analysis Report ---\nNo feedback data available.\n-------------------------------\n")
        return

    try:
        df = pd.read_csv(FEEDBACK_FILE)
        if df.empty:
            messagebox.showinfo("No Data", "No feedback data to analyze yet.")
            print("\n--- Feedback Analysis Report ---\nNo feedback data available.\n-------------------------------\n")
            return

        print("\n" + "="*50)
        print("    CUSTOMER FEEDBACK ANALYSIS REPORT    ")
        print("="*50 + "\n")

        print("--- 1. Sentiment Distribution ---")
        print(df['Sentiment'].value_counts().to_string())
        print("\n" + "-"*40 + "\n")

        print("--- 2. Individual Feedback Entries ---")
        for _, row in df.sort_values(by='Timestamp', ascending=False).iterrows():
            feedback_display = row['Feedback'].replace('\n', ' ').strip()
            print(f"Customer Name: {row['Customer Name']}\nSentiment    : {row['Sentiment']}\nFeedback     : {feedback_display[:100]}{'...' if len(feedback_display) > 100 else ''}\nTimestamp    : {row['Timestamp']}\n" + "-" * 30)
        print("\n" + "-"*40 + "\n")

        print("--- 3. Top 10 Most Frequent Words (Positive Feedback) ---")
        positive_df = df[df['Sentiment'] == 'Positive']
        if not positive_df.empty:
            all_words = ' '.join(positive_df['Feedback'].apply(clean_text)).split()
            stop_words = set(['the', 'a', 'an', 'is', 'it', 'to', 'and', 'of', 'for', 'was', 'very', 'good', 'great', 'this', 'that', 'with', 'i', 'my', 'had'])
            filtered_words = {word: count for word, count in Counter(all_words).items() if word not in stop_words}
            
            if filtered_words:
                for word, count in Counter(filtered_words).most_common(10):
                    print(f"- {word}: {count} times")
            else:
                print("No meaningful words found in positive feedback.")
        else:
            print("No positive feedback to analyze.")
        print("\n" + "="*50 + "\n")
        messagebox.showinfo("Analysis Complete", "Analysis results printed to console.")

    except pd.errors.EmptyDataError:
        messagebox.showinfo("No Data", "The CSV file is empty. Please submit some feedback first.")
        print("\n--- Feedback Analysis Report ---\nThe CSV file is empty.\n-------------------------------\n")
    except Exception as e:
        messagebox.showerror("Analysis Error", f"Error during analysis: {e}")
        print(f"\nError during analysis: {e}\n")

# --- Tkinter GUI Setup ---
root = tk.Tk()
root.title("Customer Feedback System")
root.geometry("500x450")
root.resizable(False, False)

input_frame = tk.LabelFrame(root, text="Submit New Feedback", padx=15, pady=15)
input_frame.pack(pady=10, padx=10, fill="x")

tk.Label(input_frame, text="Customer Name:", anchor="w").grid(row=0, column=0, sticky="w", pady=2)
name_entry = tk.Entry(input_frame, width=40)
name_entry.grid(row=0, column=1, sticky="ew", pady=2, padx=5)

tk.Label(input_frame, text="Feedback Comment:", anchor="w").grid(row=1, column=0, sticky="nw", pady=2)
feedback_entry = tk.Text(input_frame, height=5, width=40, wrap="word")
feedback_entry.grid(row=1, column=1, sticky="ew", pady=2, padx=5)

tk.Label(input_frame, text="Sentiment:", anchor="w").grid(row=2, column=0, sticky="w", pady=2)
sentiment_options = ["Positive", "Neutral", "Negative"]
sentiment_var = tk.StringVar(root)
sentiment_var.set(sentiment_options[0])
tk.OptionMenu(input_frame, sentiment_var, *sentiment_options).grid(row=2, column=1, sticky="ew", pady=2, padx=5)

input_frame.grid_columnconfigure(1, weight=1)

button_frame = tk.Frame(root, padx=10, pady=5)
button_frame.pack(pady=5)

tk.Button(button_frame, text="Submit Feedback", command=submit_feedback, bg='#4CAF50', fg='white', font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)
tk.Button(button_frame, text="Analyze Feedback", command=analyze_feedback, bg='#2196F3', fg='white', font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)

initialize_feedback_file()
root.mainloop()