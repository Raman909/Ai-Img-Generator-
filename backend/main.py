import os
import uuid 
from datetime import datetime, timezone

from bson import ObjectId
from dotenv import load_dotenv
from fastapi import Depends, FastAPI , HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from huggingface_hub import InferenceClient
from pydantic import BaseModel, EmailStr


from auth import(
    create_token,
    get_user_id,
    hash_password,
    varify_password
)


from database import chats , image, user as users

load_dotenv()

app =FastAPI()


os.makedirs("generated",exist_ok =True)
app.mount("/generated", StaticFiles(directory="generated"), name="generated")
frontend_origins = os.getenv("FRONTEND_URL")
allow_origins = frontend_origins.split(",") if frontend_origins else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

hf_client = InferenceClient(
    api_key = os.getenv("HF_TOKEN")
)

class UserData(BaseModel):
    email: EmailStr
    password: str
    
class ChatData(BaseModel):
    name:str

class PromtData(BaseModel):
    prompt: str
    
@app.post("/register")
def register(data:UserData):
    if users.find_one({"email":data.email}):
        raise HTTPException(
            status_code= 400,
            detail= "user already exits"
            
        )
    new_user = {
        "email": data.email,
        "password" : hash_password(data.password),
        "created_at": datetime.now(timezone.utc)
            
             
    }
    result = users.insert_one(new_user)
    return {
            "message": "User registered",
            "user_id": str(result.inserted_id)
            
        }
        
@app.post("/login")
def login(data:UserData):
    user = users.find_one({
        "email": data.email
    })
    if not user:
        raise HTTPException(
            status_code=401,
            detail="invalid credentials"
        )
    if not varify_password(data.password, user["password"]):
        raise HTTPException(
            status_code=401,
            detail="invalid credentials"
        )
    token = create_token(str(user["_id"]))
    return {"token": token}
        
@app.post("/chats")
def create_chat(
    data:ChatData,
    user_id = Depends(get_user_id)
    
):
    chat_doc = {
        "user_id": user_id,
        "name": data.name,
        "created_at": datetime.now(timezone.utc)
    }
    result = chats.insert_one(chat_doc)
    return {"id": str(result.inserted_id), "name": data.name}
    
@app.get("/chats")
def get_chats(
    user_id = Depends(get_user_id)
    
):
    result = []
    for chat in chats.find({"user_id": user_id}).sort("created_at", -1):
        result.append({"id": str(chat["_id"]), "name": chat["name"]})
    return result
    
@app.put("/chats/{chat_id}")
def rename_chat(
    chat_id: str,
    data: ChatData,
    user_id = Depends(get_user_id)
):
    result = chats.update_one(
        {
            "_id": ObjectId(chat_id),
            "user_id": user_id
        },
        {
            "$set":{
                "name": data.name
            }
        }
    )
    if result.matched_count == 0:
        raise HTTPException(
            status_code= 404,
            detail= "Chat not found"
        )
    return{
        "message": "Chat renamed"
    }
    
@app.delete("/chats/{chat_id}")
def delete_chat(
    chat_id : str,
    user_id = Depends(get_user_id)   
):
    chat_doc = chats.find_one({"_id": ObjectId(chat_id), "user_id": user_id})
    if not chat_doc:
        raise HTTPException(status_code=404, detail="chat not found")
    chats.delete_one({"_id": ObjectId(chat_id)})
    image.delete_many({"chat_id": chat_id})
    return {"message": "chat deleted"}
    
@app.post("/generate/{chat_id}")
def generated_image(
    chat_id: str,
    data: PromtData,
    user_id = Depends(get_user_id)
):
    chat = chats.find_one({
        "_id": ObjectId(chat_id),
        "user_id": user_id
    })
    if  not chat:
        raise HTTPException(
            status_code= 404,
            detail="Chat not found"
        )
    try:
        pil_image = hf_client.text_to_image(
            data.prompt,
            model="black-forest-labs/FLUX.1-schnell"
        )
        filename = f"{uuid.uuid4()}.png"
        filepath = os.path.join("generated", filename)
        pil_image.save(filepath)
        image_url = f"{BACKEND_URL}/generated/{filename}"
        generation = {
            "user_id": user_id,
            "chat_id": chat_id,
            "prompt": data.prompt,
            "image_url": image_url,
            "created_at": datetime.now(timezone.utc)
        }
        image.insert_one(generation)
        return {"prompt": data.prompt, "image_url": image_url}
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
            
        )
@app.get("/history")
def get_history(
    user_id = Depends(get_user_id)
):
    result = []
    for img in image.find({"user_id": user_id}).sort("created_at", -1):
        result.append({
            "id": str(img["_id"]),
            "prompt": img["prompt"],
            "image_url": img["image_url"],
            "chat_id": img["chat_id"],
            "created_at": img["created_at"]
        })
    return result
@app.get("/chat/{chat_id}/image")
def get_chat_image(
    chat_id: str,
    user_id = Depends(get_user_id)
    
):
    chat = chats.find_one({
        "_id": ObjectId(chat_id),
        "user_id": user_id
    })
    if not chat: 
        raise HTTPException(
            status_code = 404,
            detail = "chat not found"
        )
    result = []
    for image in image.find({
        "chat_id": chat_id,
        "user_id": user_id
    }).sort("created_at",1):
        result.append({
            "id": str(image["_id"]),
            "prompt": image["prompt"],
            "image_url": image["image_url"],
            "created_at": image["created_at"],
            
        })
    return result
        