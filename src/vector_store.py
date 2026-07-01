import pandas as pd
import chromadb
from google import genai
from config import GOOGLE_API_KEY

# Setup Client
client_genai = genai.Client(api_key=GOOGLE_API_KEY)

def build_medical_knowledge():
    try:
        # Path must match your project structure (Data/processed_data.csv)
        df = pd.read_csv('Data/processed_data.csv')
    except FileNotFoundError:
        print("❌ Data file not found in the specified path.")
        return

    # Setup Vector Database
    chroma_client = chromadb.PersistentClient(path="./medical_vector_db")
    collection = chroma_client.get_or_create_collection(name="saha_knowledge")

    print("🚀 Starting storage process using stable model: embedding-001...")

    for index, row in df.iterrows():
        text_content = str(row['final_text']) # Ensure it is text
        
        try:
            # Using the stable embedding model
            result = client_genai.models.embed_content(
                model="embedding-001",  
                contents=text_content
            )
            
            # Extract Vector values
            embedding = result.embeddings[0].values

            # Store in ChromaDB
            collection.add(
                ids=[str(index)],
                embeddings=[embedding],
                documents=[text_content],
                metadatas=[{"disease": str(row['Disease'])}]
            )
            
            if index % 10 == 0:
                print(f"⏳ Processed {index} records...")

        except Exception as e:
            print(f"⚠️ Error at record {index}: {e}")
            continue

    print(f"✅ Success! Medical Vector Database has been created.")

if __name__ == "__main__":
    build_medical_knowledge()