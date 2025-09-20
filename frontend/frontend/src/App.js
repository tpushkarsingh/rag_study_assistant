import React, { useState } from 'react';

const App = () => {
  const [file, setFile] = useState(null);
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [uploadMessage, setUploadMessage] = useState('');

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!file) return;

    setLoading(true);
    setUploadMessage('Processing your PDF...');
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/api/v1/notes/upload-pdf', {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      if (response.ok) {
        setUploadMessage('PDF processed successfully! You can now ask questions.');
      } else {
        setUploadMessage(`Error: ${data.detail}`);
      }
    } catch (error) {
      setUploadMessage('Error during upload. Check console for details.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleChat = async () => {
    if (!question.trim()) return;

    const userMessage = { sender: 'user', text: question };
    setMessages((prevMessages) => [...prevMessages, userMessage]);
    setQuestion('');
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/api/v1/qna/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query: question }),
      });

      const data = await response.json();
      const botMessage = { sender: 'bot', text: data.answer };
      setMessages((prevMessages) => [...prevMessages, botMessage]);
    } catch (error) {
      const errorMessage = { sender: 'bot', text: 'Sorry, an error occurred.' };
      setMessages((prevMessages) => [...prevMessages, errorMessage]);
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !loading) {
      handleChat();
    }
  };

  return (
    <div style={{ padding: '20px', maxWidth: '800px', margin: 'auto', fontFamily: 'Arial, sans-serif' }}>
      <h1>AI Study Assistant 📚</h1>
      
      <div style={{ marginBottom: '20px' }}>
        <input type="file" accept=".pdf" onChange={handleFileChange} />
        <button onClick={handleUpload} disabled={loading || !file} style={{ marginLeft: '10px' }}>
          Upload PDF
        </button>
        <p>{uploadMessage}</p>
      </div>

      <div style={{ border: '1px solid #ccc', borderRadius: '8px', padding: '10px', height: '400px', overflowY: 'scroll', marginBottom: '20px' }}>
        {messages.map((msg, index) => (
          <div key={index} style={{ marginBottom: '10px', textAlign: msg.sender === 'user' ? 'right' : 'left' }}>
            <span style={{ 
                backgroundColor: msg.sender === 'user' ? '#dcf8c6' : '#f1f1f1', 
                padding: '8px 12px', 
                borderRadius: '18px', 
                display: 'inline-block' 
            }}>
              {msg.text}
            </span>
          </div>
        ))}
      </div>

      <div style={{ display: 'flex' }}>
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question..."
          style={{ flexGrow: 1, padding: '10px', borderRadius: '4px', border: '1px solid #ccc' }}
          disabled={loading}
        />
        <button onClick={handleChat} disabled={loading} style={{ marginLeft: '10px', padding: '10px 20px' }}>
          Send
        </button>
      </div>
    </div>
  );
};

export default App;