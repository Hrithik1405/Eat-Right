
import { useState } from "react";
import "./App.css";

type Food = {
  id: number;
  name: string;
  category: "VEG" | "EGG" | "NON-VEG";
  calories: number;
  protein: number;
  price: number;
  image: string;
};

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

const foods: Food[] = [
  { id: 1, name: "Grilled Chicken Power Bowl", category: "NON-VEG", calories: 520, protein: 42, price: 249, image: "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=240" },
  { id: 2, name: "Peri-Peri Chicken Rice Bowl", category: "NON-VEG", calories: 560, protein: 45, price: 269, image: "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=240" },
  { id: 3, name: "Paneer Protein Bowl", category: "VEG", calories: 610, protein: 32, price: 229, image: "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=240" },
  { id: 4, name: "Tofu & Edamame Green Bowl", category: "VEG", calories: 540, protein: 29, price: 239, image: "https://images.unsplash.com/photo-1547592180-85f173990554?w=240" },
  { id: 5, name: "Lean Egg & Rice Bowl", category: "EGG", calories: 490, protein: 24, price: 199, image: "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=240" },
  { id: 6, name: "Classic Egg Salad", category: "EGG", calories: 360, protein: 26, price: 179, image: "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=240" },
  { id: 7, name: "Power Egg Sandwich", category: "EGG", calories: 430, protein: 29, price: 189, image: "https://images.unsplash.com/photo-1525351484163-7529414344d8?w=240" },
  { id: 8, name: "Chicken & Egg Club Sandwich", category: "NON-VEG", calories: 480, protein: 38, price: 229, image: "https://images.unsplash.com/photo-1525351484163-7529414344d8?w=240" },
  { id: 9, name: "Grilled Chicken Protein Wrap", category: "NON-VEG", calories: 450, protein: 38, price: 229, image: "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?w=240" },
  { id: 10, name: "Paneer Tikka Power Wrap", category: "VEG", calories: 510, protein: 27, price: 219, image: "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?w=240" },
  { id: 11, name: "Chicken Quinoa Salad", category: "NON-VEG", calories: 420, protein: 38, price: 259, image: "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=240" },
  { id: 12, name: "Chickpea & Egg Salad", category: "EGG", calories: 390, protein: 24, price: 199, image: "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=240" },
  { id: 13, name: "Greek Yogurt Fruit Bowl", category: "VEG", calories: 280, protein: 22, price: 149, image: "https://images.unsplash.com/photo-1490474418585-ba9bad8fd0ea?w=240" },
  { id: 14, name: "Whey Overnight Oats", category: "VEG", calories: 360, protein: 30, price: 179, image: "https://images.unsplash.com/photo-1517673132405-a56a62b18caf?w=240" },
  { id: 15, name: "Banana Peanut Butter Shake", category: "VEG", calories: 390, protein: 32, price: 199, image: "https://images.unsplash.com/photo-1553530666-ba11a7da3888?w=240" },
  { id: 16, name: "Two Boiled Eggs", category: "EGG", calories: 150, protein: 13, price: 79, image: "https://images.unsplash.com/photo-1525351484163-7529414344d8?w=240" },
  { id: 17, name: "Grilled Chicken Bites", category: "NON-VEG", calories: 220, protein: 32, price: 169, image: "https://images.unsplash.com/photo-1532550907401-a500c9a57435?w=240" },
  { id: 18, name: "Roasted Sweet Potato Wedges", category: "VEG", calories: 210, protein: 4, price: 99, image: "https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=240" },
];

const suggestions = [
  "Which food has the highest protein?",
  "What is the cheapest vegetarian food?",
  "Does the menu contain quinoa?",
  "How many calories are in the Paneer Protein Bowl?",
];

function App() {
  const [activeTab, setActiveTab] = useState<"menu" | "ai">("menu");
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "assistant",
      content: "Hi! I'm Eat Right AI. Ask me anything about our menu, nutrition, protein, calories or prices.",
    },
  ]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);

  const sendMessage = async (text?: string) => {
    const userQuestion = (text ?? question).trim();

    if (!userQuestion || loading) return;

    setMessages((previous) => [
      ...previous,
      { role: "user", content: userQuestion },
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await fetch("http://127.0.0.1:8000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: userQuestion }),
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();

      setMessages((previous) => [
        ...previous,
        { role: "assistant", content: data.answer },
      ]);
    } catch (error) {
      console.error("Chat API error:", error);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: "Sorry, I couldn't connect to Eat Right AI. Please try again.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-background">
      <main className="restaurant-container">
        <header className="restaurant-header">
          <h1>Eat Right</h1>
          <p>A Healthy Cheat Meal Destination</p>
        </header>

        <div className="header-divider" />

        <nav className="tab-navigation">
          <button
            className={`tab-button ${activeTab === "menu" ? "active" : ""}`}
            onClick={() => setActiveTab("menu")}
          >
            Menu
          </button>

          <button
            className={`tab-button ${activeTab === "ai" ? "active" : ""}`}
            onClick={() => setActiveTab("ai")}
          >
            Ask our AI
          </button>
        </nav>

        {activeTab === "menu" ? (
          <section className="menu-content">
            <div className="menu-title-row">
              <h2>Our Menu</h2>
              <span>{foods.length} items</span>
            </div>

            <div className="food-list">
              {foods.map((food) => (
                <article className="food-item" key={food.id}>
                  <div className="food-details">
                    <span className={`food-category ${food.category.toLowerCase()}`}>
                      <span className="category-dot" />
                      {food.category}
                    </span>

                    <h3>{food.name}</h3>

                    <div className="food-nutrition">
                      <span>{food.calories} kcal</span>
                      <span>•</span>
                      <span>{food.protein}g protein</span>
                    </div>

                    <strong className="food-price">₹{food.price}</strong>
                  </div>

                  <div className="food-image-wrapper">
                    <img
                      src={food.image}
                      alt={food.name}
                      className="food-image"
                      loading="lazy"
                    />
                  </div>
                </article>
              ))}
            </div>
          </section>
        ) : (
          <section className="ai-chat">
            <div className="ai-welcome">
              <div className="ai-avatar">✦</div>
              <div>
                <h2>Eat Right AI</h2>
                <p>Your personal nutrition assistant</p>
              </div>
            </div>

            <div className="chat-messages">
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`message-row ${message.role}`}
                >
                  <div className="message-bubble">
                    {message.content}
                  </div>
                </div>
              ))}

              {loading && (
                <div className="message-row assistant">
                  <div className="message-bubble typing">
                    Eat Right AI is thinking...
                  </div>
                </div>
              )}
            </div>

            <div className="suggested-questions">
              <p>Try asking</p>

              {suggestions.map((item) => (
                <button
                  key={item}
                  type="button"
                  disabled={loading}
                  onClick={() => sendMessage(item)}
                >
                  {item}
                </button>
              ))}
            </div>

            <form
              className="chat-input-area"
              onSubmit={(event) => {
                event.preventDefault();
                sendMessage();
              }}
            >
              <input
                type="text"
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder="Ask anything about our menu..."
                disabled={loading}
              />

              <button
                type="submit"
                disabled={!question.trim() || loading}
                aria-label="Send message"
              >
                ➤
              </button>
            </form>

            <p className="ai-disclaimer">
              Eat Right AI answers using our restaurant menu.
            </p>
          </section>
        )}

        <footer className="restaurant-footer">
          REAL FOOD. SMART FUEL.
        </footer>
      </main>
    </div>
  );
}

export default App;
