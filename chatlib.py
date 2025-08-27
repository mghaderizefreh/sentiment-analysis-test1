from pathlib import Path
import os
from openai import OpenAI
import google.generativeai as genai
import pandas as pd
class openai:
    client = None
    _allmodels = pd.read_csv("openAI_models.csv")
    _models = _allmodels['Model'].values
    _modelDescriptions = _allmodels['Description'].values
    def KWARGS(self):
        '''
        return kwargs. for debugging
        '''
        return self.kwargs
    def HISTORY(self):
        '''
        return _history. for debugging
        '''
        return self._history
    def MESSAGE(self):
        '''
        return message. for debugging
        '''
        return self.message
    def CLIENT(self):
        '''
        return client. for debugging
        '''
        return self.client
    def __init__(self, verbose):
        '''
        Gives an object that can be used to communicate with chatGPT
        '''
        try: 
            apikey=os.environ.get("OPENAI_API_KEY")
        except KeyError:
            print("api key not set. Set it in OPENAI_API_KEY")
        self.Reset()
        self.client = OpenAI(api_key=apikey)
        self.setModel(13, verbose)
        if verbose:
            print("for setting a new model use setModel(modelName) or setModel() for interactive")
    def setModel(self, selection = 0, verbose = True):
        if (isinstance(selection, int)):
            if selection == 0:
                print(f"The options as of 14 Aug 2025 are:")
                for i in range(len(self._models)):
                    print(f"{i+1} - {self._models[i]}")
                while selection not in [i for i in range(1, len(self._models)+1)]:
                    selection = int(input(f"select your input (must be between {1} and {len(self._models)}): "))
            self.model = self._models[selection - 1]
        elif (isinstance(selection, str)):
            self.model = selection
        else:
            raise TypeError("selection must be a non-negative int or str")
        if verbose:
            print(f"model {self.model} selected")
        try:
            descr = self._modelDescriptions[self._models.tolist().index(self.model)]
        except ValueError:
            descr = "No description available for this model. Was it a typo?"
        if (verbose):
            print(f"Description: {descr}")


    def Reset(self):
        '''
        Clear message and kwargs and also the _history.
        '''
        self.kwargs = {}
        self._history = []
        self.message = []
    def Optset(self, key, value):
        '''
        Set temperature or any other variable for chatting
        '''
        self.kwargs[key] = value
    def __printStream(self,stream, hist):
        for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                print(chunk.choices[0].delta.content, end = "")
                hist.append(chunk.choices[0].delta.content)
        hist.append("\n\n")
        print("")
        return(hist)
    def __printResponse(self, stream, hist, printResponse = True):
        '''
        Print the response from the stream
        '''
        from rich.console import Console
        from rich.markdown import Markdown
        if printResponse:
            console = Console()
            rndmd = Markdown(stream.output_text)
            console.print(rndmd)
            print("")
        hist.append(stream.output_text)
        hist.append("\n\n")
        return(hist)
    def Chat(self,msg, role = "user"):
        '''
        Just ask any question
        '''
        if role == "user":
            self._history.append('--User: ') 
        elif role == "system":
            self._history.append('<<System>> ')
        self._history.append(msg)
        self._history.append('\n\n')
        self.message.append({"role":role, "content":msg})
        stream = self.client.chat.completions.create(
            model = self.model,
            messages = self.message,
            stream = True,
            **self.kwargs
            )
        if role == "user":
            self._history = self.__printStream(stream, self._history)
    def Responses(self,msg, role = "user", printResponse = True):
        '''
        Just ask any question - the new API
        '''
        if role == "user":
            self._history.append('--User: ') 
        elif role == "system":
            self._history.append('<<System>> ')
        self._history.append(msg)
        self._history.append('\n\n')
        self.message.append({"role":role, "content":msg})
        stream = self.client.responses.create(
            model = self.model,
            input = self.message,
            **self.kwargs
            )
        if role == "user":
            self._history = self.__printResponse(stream, self._history, printResponse)
            return stream
    
    def History(self):
        '''
        Get the whole history in lines
        '''
        return("".join([self._history[i] for i in range(len(self._history))]))
    
class google:
    client = None
    _models = ["gemini-1.5-flash","gemini-2.0-flash"]
    def KWARGS(self):
        '''
        return kwargs. for debugging
        '''
        return self.kwargs
    def HISTORY(self):
        '''
        return _history. for debugging
        '''
        return self._history
    def MESSAGE(self):
        '''
        return `chat` in gemeini vocab. for debugging
        '''
        return self.message
    def CLIENT(self):
        '''
        return client. for debugging
        '''
        return self.client
    def __init__(self):
        '''
        Gives an object that can be used to communicate with chatGPT
        '''
        try:
            apikey = os.environ.get("GEMINI_API_KEY")
        except KeyError:
            print("api key must be set. Set it in GEMINI_API_KEY")
        genai.configure(api_key=apikey)
        self.setModel(2)
        self.Reset()

    def setModel(self, selection = 0):
        if (isinstance(selection, int)):
          if selection == 0:
            print(f"The options as of 29 Jan 2025 are:")
            for i in range(len(self._models)):
                print(f"{i+1} - {self._models[i]}")
            while selection not in [i for i in range(1, len(self._models)+1)]:
                selection = int(input(f"select your input (must be between {1} and {len(self._models)}): "))
          self.model = genai.GenerativeModel(self._models[selection - 1])
        elif (isinstance(selection, str)):
          self.model = genai.GenerativeModel(selection)
        print(f"model {self.model} selected")

    def Reset(self):
        '''
        Clear message and kwargs and also the _history.
        '''
        self.kwargs = {}
        self._history = []
        self.message = self.model.start_chat(history = []) #TODO: check if ok; nope

    def _printStream(self,stream, hist):
        for chunk in stream:
            print(chunk.text, end = "")
            hist.append(chunk.text)
        hist.append("\n\n")
        print("")
        return(hist)

    def Chat(self, msg, role = "user"):
        '''
        Just ask any question
        '''
        if role == "user" :
            self._history.append('--User: ')
        elif role == "system":
            self._history.append('<<System>>')
        self._history.append(msg)
        self._history.append('\n\n')
        if (role == "system"):
            self.model = genai.GenerativeModel(
                    model_name = self.model.model_name.split('/')[1],
                    system_instruction = msg)
            self.message = self.model.start_chat(history = [])
        else:
            stream = self.message.send_message(msg, stream = True)
            self._history = self._printStream(stream, self._history)

    def History(self):
        '''
        Get the whole history in lines
        '''
        return("".join([self._history[i] for i in range(len(self._history))]))
