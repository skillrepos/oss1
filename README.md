# Open Source System One Models
## Learn to customize and use alternatives to Jev in your AI applications

Repository for Open Source System One Models hands-on workshop

These instructions will guide you through configuring a GitHub Codespaces environment that you can use to run the course labs. 

<br><br>

**1. Change your codespace's default timeout from 30 minutes to longer.**
To do this, when logged in to GitHub, go to https://github.com/settings/codespaces and scroll down on that page until you see the *Default idle timeout* section. Adjust the value as desired.

<br><br>

![Changing codespace idle timeout value](./images/aa4.png?raw=true "Changing codespace idle timeout value")

<br><br>

**2. Click on the button below to start a new codespace from this repository.**

Click here ➡️  [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/skillrepos/oss1?quickstart=1)

<br><br>

**3. Then click on the option to create a new codespace.**

![Creating a new codespace](./images/oss1.png?raw=true "Creating a new codespace")

This will run for several minutes while it gets everything ready.

The codespace may open in Restricted Mode with a banner asking whether you trust the authors
of the files. Click **Trust Folder & Continue**. 

![Trust workspace](./images/ollama48.png?raw=true "Trust workspace")

After the initial startup, it will run a script to setup the python environment, install needed python pieces, install Ollama, and then download the models we will use. This will take around 12 more minutes to run.

The codespace is ready to use when its terminal returns to a prompt.

<br><br>

**4. Run the *warm-up* script for faster model interactions.**

This loads each model into memory once, so the first step of a lab is not the slow one.

```
python scripts/warmup.py
```

Every line of the output should start with `ok`. (If you happen to hit an error where the script gets interrupted, run it again.)

![Warm-up script output](./images/oss2.png?raw=true "Warm-up script output")

<br><br>

**5. Open up the *labs.md* file so you can follow along with the labs.**
You can either open it in a separate browser instance or open it in the codespace. 

<br><br>

**Now, you are ready for the labs!**

<br><br>


**NOTE: If your codespace times out and you need to reopen it**

1. Go to https://github.com/your_github_userid/codespaces
2. Find the codespace in the list, right-click, and select *Open in browser*
3. Repeat step 4 from the main section above to run the warmup script again.
<br/><br/>

**Troubleshooting**

- **`model requires a newer version of Ollama`**: run `ollama --version`. The labs need 0.40 or later. Re-run `curl -fsSL https://ollama.com/install.sh | sh`.
- **`connection refused` on port 11434**: the Ollama server is not running. Start it with `ollama serve &`.
- **A step that uses llama3.2 seems stuck**: replies take 30 seconds to 2 minutes on the codespace CPU.
- **Lab 2 stops to download a model, or cannot find one**: run `bash scripts/getModels.sh` from the top of the repo.
- **`../models/lumina-router not found` in Lab 2**: run `python fit_router.py` (step 5) before `python ask_router.py`.
