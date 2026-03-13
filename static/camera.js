const video = document.getElementById("camera")

navigator.mediaDevices.getUserMedia({video:true})
.then(stream => {
    video.srcObject = stream
})

const canvas = document.createElement("canvas")
const ctx = canvas.getContext("2d")

setInterval(() => {

    canvas.width = video.videoWidth
    canvas.height = video.videoHeight

    ctx.drawImage(video,0,0)

    fetch("/detect_faces",{
        method:"POST",
        body: canvas.toDataURL("image/jpeg")
    })

    .then(res => res.json())
    .then(data => {

        if(data.multiple){

            showAlert("Warning! Multiple persons detected")

            fetch("/log",{
                method:"POST",
                headers:{
                    "Content-Type":"application/json"
                },
                body:JSON.stringify({
                    name: document.getElementById("name").value,
                    branch: document.getElementById("branch").value,
                    college: document.getElementById("college").value,
                    violation:"Multiple Faces Detected",
                    duration:"-"
                })
            })

        }

    })

},5000)