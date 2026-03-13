let name = ""
let branch = ""
let college = ""
let blurStart = null
let studentName = ""
let lastTabViolation = 0


function showAlert(message){

// create voice
let speech = new SpeechSynthesisUtterance(message)
speech.rate = 1
speech.pitch = 1
speech.volume = 1

// speak first
speechSynthesis.speak(speech)

// show popup after voice starts
setTimeout(()=>{
alert(message)
},200)

}
function startExam(){

name = document.getElementById("name").value
branch = document.getElementById("branch").value
college = document.getElementById("college").value

if(name === "" || branch === "" || college === ""){
alert("Please fill all details")
return
}

document.getElementById("exam").style.display = "block"

totalTime = 30 * 60

startTimer()

}
function logViolation(type, duration="-"){

fetch("/log",{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({
name:name,
branch:branch,
college:college,
violation:type,
duration:duration
})
})

}

// 1 Tab Switch Detection


window.addEventListener("blur", () => {
    blurStart = Date.now()
})

window.addEventListener("focus", () => {

    if(blurStart !== null){

        let now = Date.now()

        // prevent repeated alerts within 5 seconds
        if(now - lastTabViolation < 5000){
            blurStart = null
            return
        }

        let seconds = Math.floor((Date.now() - blurStart) / 1000)

        let hrs = Math.floor(seconds / 3600)
        let mins = Math.floor((seconds % 3600) / 60)
        let secs = seconds % 60

        let duration =
        String(hrs).padStart(2,'0') + ":" +
        String(mins).padStart(2,'0') + ":" +
        String(secs).padStart(2,'0')

        showAlert("Warning! Tab switching detected")

        logViolation("Tab Switch", duration)

        lastTabViolation = now
        blurStart = null
    }

})
// 2 Window Resize Detection

window.addEventListener("resize",()=>{

let width = window.innerWidth
let height = window.innerHeight

let screenWidth = screen.width
let screenHeight = screen.height

if(width < screenWidth*0.8 || height < screenHeight*0.8){
showAlert("Warning! Window resize detected")
logViolation("Window Resize")

}

})

// 3 Keyboard Blocking

document.addEventListener("keydown",(e)=>{

if(e.ctrlKey && (e.key==="c" || e.key==="v")){

e.preventDefault()
showAlert("Warning! Copy or paste is not allowed")
logViolation("Copy/Paste Attempt")

}

if(e.key==="F12"){

e.preventDefault()
showAlert("Warning! Inspect Attempt")
logViolation("Inspect Attempt")

}

})

// 4 Idle Detection

let idleTimer

function resetIdle(){

clearTimeout(idleTimer)

idleTimer = setTimeout(()=>{
showAlert("Warning! You were idle for more than 60 seconds")
logViolation("Idle > 60 seconds")

},60000)

}

function submitExam(){

alert("Exam submitted successfully")

document.getElementById("exam").style.display = "none"

}

document.addEventListener("mousemove",resetIdle)
document.addEventListener("keydown",resetIdle)

resetIdle()

let totalTime = 30 * 60
let timer = null

function startTimer(){

if(timer){
clearInterval(timer)
}

timer = setInterval(()=>{

totalTime--

let minutes = Math.floor(totalTime/60)
let seconds = totalTime % 60

document.getElementById("time").innerText =
minutes + ":" + (seconds < 10 ? "0" : "") + seconds

updateProgressBar()

if(totalTime <= 0){

clearInterval(timer)

alert("Time is up! Exam submitted.")

submitExam()

}

},1000)

}

function updateProgressBar(){

let totalExamTime = 30 * 60
let progress = ((totalExamTime - totalTime) / totalExamTime) * 100

document.getElementById("progress-bar").style.width = progress + "%"

}