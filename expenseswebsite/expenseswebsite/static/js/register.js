// console.log("It is working");
// user details validations for frontend

const usernameField = document.querySelector("#usernameField");
const feedBackArea = document.querySelector(".invalid_feedback");
const emailField = document.querySelector("#emailField");
const EmailfeedBackArea = document.querySelector(".EmailfeedBackArea");
const PasswordField = document.querySelector("#passwordField");
const PasswordfeedBackArea = document.querySelector(".passwordfeedBackArea");
const showPasswordToggle = document.querySelector(".showPasswordToggle");
const submitBtn = document.querySelector(".submit-btn");


const handleToggleInput=(e) => {
    if(showPasswordToggle.textContent=='SHOW'){
      showPasswordToggle.textContent='HIDE';
      PasswordField.setAttribute("type", "text");
    }else {
      showPasswordToggle.textContent='SHOW';
      PasswordField.setAttribute("type", "password");
    }
};

showPasswordToggle.addEventListener("click",handleToggleInput);
usernameField.addEventListener("keyup", (e) => {  // Pass 'e' as the argument
    console.log("77777", 7777777);

    const usernameVal = e.target.value;  // Access 'e' correctly
    // API call
    if (usernameVal.length > 0) {
        fetch("/authentication/validate-username/", {
            body: JSON.stringify({ username: usernameVal }),
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            }

        }).then((res) => res.json())
          .then((data) => {
              console.log("data", data);
              if(data.username_error){
                submitBtn.setAttribute('disabled', 'disabled');
                submitBtn.disabled = true;
                usernameField.classList.add("is-invalid");
                feedBackArea.style.display = "block";
                feedBackArea.innerHTML = `<p>${data.username_error}</p>`;
              }
              else{
                usernameField.classList.remove("is-invalid");
                feedBackArea.style.display= "none";
                feedBackArea.innerHTML= "";
                submitBtn.removeAttribute('disabled');
              }
          });
    }
});


emailField.addEventListener("keyup", (e) => {
    const emailVal = e.target.value;

    if (emailVal.length > 0) {
        fetch("/authentication/validate-email/", {
            body: JSON.stringify({ email: emailVal }),
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            }

        }).then((res) => res.json())
          .then((data) => {
              console.log("data", data);
              if(data.email_error){
                submitBtn.setAttribute('disabled', 'disabled');
                submitBtn.disabled = true;
                emailField.classList.add("is-invalid");
                EmailfeedBackArea.style.display = "block";
                EmailfeedBackArea.innerHTML = `<p>${data.email_error}</p>`;
              }
              else{
                emailField.classList.remove("is-invalid");
                EmailfeedBackArea.style.display= "none";
                EmailfeedBackArea.innerHTML= "";
                submitBtn.removeAttribute('disabled');
              }
          });
    }
})


passwordField.addEventListener("keyup", (e) => {
  const passwordVal = e.target.value;

  if (passwordVal.length > 0) {
      fetch("/authentication/validate-password/", {
          body: JSON.stringify({ password: passwordVal }),
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          }

      }).then((res) => res.json())
        .then((data) => {
            console.log("data", data);
            if(data.email_error){
              PasswordField.classList.add("is-invalid");
              PasswordfeedBackArea.style.display = "block";
              PasswordfeedBackArea.innerHTML = `<p>${data.password_error}</p>`;
            }
            else{
              PasswordField.classList.remove("is-invalid");
              PasswordfeedBackArea.style.display= "none";
              PasswordfeedBackArea.innerHTML= "";
            }
        });
  }
})
