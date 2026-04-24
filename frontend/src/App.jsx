import { useState } from 'react'
import axios from 'axios'
import './App.css'

const questions = [
  {
    id: 0,
    question: "😊 How are you feeling today?",
    icon: "💭",
    options: ["Happy", "Sad", "Excited", "Relaxed", "Adventurous", "Romantic"]
  },
  {
    id: 1,
    question: "🎭 What genre do you prefer?",
    icon: "🎬",
    options: ["Action", "Comedy", "Drama", "Horror", "Sci-Fi", "Thriller", "Romance", "Documentary"]
  },
  {
    id: 2,
    question: "📽️ Do you want a Movie or a TV Show?",
    icon: "🎥",
    options: ["Movie", "TV Show", "Both are fine"]
  },
  {
    id: 3,
    question: "🌍 Any language preference?",
    icon: "🌐",
    options: ["English", "Hindi", "Telugu", "Tamil", "Any"]
  }
]

function App() {
  const [step, setStep] = useState(0)
  const [answers, setAnswers] = useState({})
  const [loading, setLoading] = useState(false)
  const [recommendations, setRecommendations] = useState(null)
  const [showQuestions, setShowQuestions] = useState(true)

  const handleOptionSelect = async (option) => {
    const newAnswers = { ...answers, [step]: option }
    setAnswers(newAnswers)

    if (step < questions.length - 1) {
      setStep(step + 1)
    } else {
      setShowQuestions(false)
      setLoading(true)
      try {
        const query = `
Mood: ${newAnswers[0]}
Preferred Genre: ${newAnswers[1]}
Content Type: ${newAnswers[2]}
Language: ${newAnswers[3]}
`
        const response = await axios.post('/api/recommend', { query })
        setRecommendations(response.data.recommendations)
      } catch (error) {
        console.error('Error:', error)
        setRecommendations('Sorry, something went wrong. Please try again.')
      }
      setLoading(false)
    }
  }

  const handleRestart = () => {
    setStep(0)
    setAnswers({})
    setRecommendations(null)
    setShowQuestions(true)
  }

  return (
    <div className="app">
      <div className="header">
        <h1>🎬 Movie Recommender</h1>
        <p>Tell us what you're in the mood for!</p>
      </div>

      <div className="content-container">
        {showQuestions ? (
          <div className="question-card">
            <div className="progress-bar">
              <div 
                className="progress-fill" 
                style={{ width: `${((step + 1) / questions.length) * 100}%` }}
              ></div>
            </div>
            
            <div className="question-icon">{questions[step].icon}</div>
            <h2 className="question-text">{questions[step].question}</h2>
            
            <div className="options-grid">
              {questions[step].options.map((option, idx) => (
                <button
                  key={idx}
                  className="option-btn"
                  onClick={() => handleOptionSelect(option)}
                >
                  {option}
                </button>
              ))}
            </div>

            <div className="step-indicator">
              Question {step + 1} of {questions.length}
            </div>
          </div>
        ) : (
          <div className="results-container">
            {loading ? (
              <div className="loading-container">
                <div className="loader"></div>
                <p>Finding the perfect watch for you...</p>
              </div>
            ) : (
              <>
                <div className="preferences-summary">
                  <h3>Your Preferences</h3>
                  <div className="tags">
                    {Object.values(answers).map((ans, idx) => (
                      <span key={idx} className="tag">{ans}</span>
                    ))}
                  </div>
                </div>

                <div className="recommendations">
                  <h3>🍿 Your Personalized Recommendations</h3>
                  <div className="recommendations-content">
                    {recommendations}
                  </div>
                </div>

                <button className="restart-btn" onClick={handleRestart}>
                  🔄 Start Again
                </button>
              </>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default App