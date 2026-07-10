import { useEffect,useState } from "react";
import api from "./api";
import "./index.css";


function App(){
  const [email,setEmail] = useState("");
  const [password,setpassword] = useState("");
  const [token, setToken] = useState(
    localStorage.getItem("token")
  );

  const [chats,setchats] = useState([]);
  const [selectedChat, setSelectedChat] = useState(null)
  const [prompt, setprompt] = useState("")
  const [history, sethistory] = useState([]);
  const [loading,setloading] = useState(false)
  const [showPassword, setShowPassword] = useState(false);
  const [loggingIn, setLoggingIn] = useState(false);
  const [registering, setRegistering] = useState(false);
  const login = async () => {
    try{
      setLoggingIn(true);
      const response = await api.post("/login",{
        email,
        password
      });
      localStorage.setItem(
        "token",
        response.data.token
      );
      setToken(response.data.token);

    }catch(error){
      alert(
        error.response?.data?.detail || "login failed"
      );

    } finally {
      setLoggingIn(false);
    }

  };
  const register = async () => {
    try {
      setRegistering(true);
      await api.post("/register",{
        email,
        password
      });
      alert("register successfully");
    }catch (error){
      alert(
        error.response?.data?.detail || "registration failed"
      );
    } finally {
      setRegistering(false);
    }
  };
  const loadChats = async () => {
    try {
      const response  = await api.get("/chats");
      setchats(response.data);
    }catch(error){
      if (error.response?.status === 401){
        localStorage.removeItem("token");
        setToken(null);
        setchats([]);
        setSelectedChat(null);
      }
    }
    // const response = await api.get("/chats");
    // setchats(response.data);

  };
  const loadHistory  = async () => {
    try{
      const response  = await api.get("/history");
      sethistory(response.data);


    }catch(error){
      if(error.response?.status === 401){
        localStorage.removeItem("token");
        setToken(null);
        sethistory([]);

      }
    }
    
    // sethistory(response.data);
    
  };
  const createChat = async () =>{
    const name = window.prompt("Enter chat name");
    if (!name) return;
    await api.post("/chats", { name });
    loadChats();
  };
  const renameChat = async (chat) => {
    const name = window.prompt("Enter new chat name", chat.name);
    if (!name) return;
    await api.put(`/chats/${chat.id}`, { name });
    loadChats();
  };
  const deleteChat = async (id) => {
    await api.delete(`/chats/${id}`);
    setSelectedChat(null);
    loadChats();
    loadHistory();
  };
  const generateImage = async () => {

    if(!selectedChat){
      alert("please select a chat")
      return;

    }
    if (!prompt.trim()){
      alert("Enter a prompt");
      return;
    }
    try {
      setloading(true);
      await api.post(`/generate/${selectedChat.id}`, { prompt });
      setprompt("");
      await loadHistory();
    } catch (error) {
      alert(
        error.response?.data?.detail || "image generation failed "
      );
      
    } finally{
      setloading(false);

    }
  };
  const logout =() =>{
    localStorage.removeItem("token");
    setToken(null);

  };
  useEffect(()=>{
    if (token) {
      loadChats();
      loadHistory();

    }

  },[token]);
  if (!token){
    return (
      <div className="auth">
      <h1>AI Image Generator</h1>
      <input
        placeholder="Email"
        value={email}
        onChange={(event) => 
        setEmail(event.target.value)
        }
      />
      <div className="password-field">
        <input
        type={showPassword ? "text" : "password"}
          placeholder="Password"
          value={password}
          onChange={(event) =>
          setpassword(event.target.value)
          }
        />
        <button
          type="button"
          className="toggle-password"
          onClick={() => setShowPassword(!showPassword)}
          aria-label={showPassword ? "Hide password" : "Show password"}
        >
          {showPassword ? (
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" />
              <circle cx="12" cy="12" r="3" />
              <line x1="3" y1="21" x2="21" y2="3" />
            </svg>
          ) : (
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" />
              <circle cx="12" cy="12" r="3" />
            </svg>
          )}
        </button>
      </div>
      <button onClick={login} disabled={loggingIn || registering}>
      {loggingIn ? "Logging in..." : "login"}
      </button>
      <button onClick={register} disabled={loggingIn || registering}>
      {registering ? "Registering..." : "Register"}
      </button>
      </div>
    );

  }
  return (
    <div className="app">
    <aside>
      <h2>
        Chats
      </h2>
      <button onClick={createChat}>
      +New chat
      </button>
      {chats.map((chat)=>(
        <div
        className="chat"
        key={chat.id}
        >
        <span onClick={() => 
        setSelectedChat(chat)
        }
        >
        {chat.name}
        </span>
        <button onClick={() => renameChat(chat)}>
      Rename
      </button>

      <button onClick={()=>deleteChat(chat.id)
      }
      >
      Delete
      </button>

    </div>
  ))}
  <button onClick={logout}>
      logout
      </button>
    </aside>
    <main>
      <h1>
        {selectedChat
        ? selectedChat.name
        :"Ai Image Generator"}

      </h1>
      <div className="generator">
      <input
        placeholder="Describe your image..."
        value={prompt}
        onChange={(event)=> 
        setprompt(event.target.value)
        }

      />
      <button onClick={generateImage}
      disabled = {loading}
      >
      {loading
      ? "Generating..."
      :"generate"}

      
      </button>


      </div>
      <h2>
       generation history 
      </h2>
      <div className="history">
        {history.map((item) => (
          <div className="image-card"
          key={item.id}
          >
          <img
          src = {item.image_url}
          alt={item.prompt}

          />
          <p>{item.prompt}</p>
          <a href={item.image_url}
          download
          > download</a>
          </div>
        ))}
      </div>
    </main>

    </div>
  );
}
export default App;