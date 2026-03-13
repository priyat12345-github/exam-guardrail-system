function sendMessage(){

let input = document.getElementById("userInput").value
let messages = document.getElementById("chat-messages")

messages.innerHTML += "<p><b>You:</b> "+input+"</p>"

fetch("/chatbot",{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({message:input})
})
.then(res=>res.json())
.then(data=>{

messages.innerHTML += "<p><b>Bot:</b> "+data.reply+"</p>"

})

document.getElementById("userInput").value=""
}