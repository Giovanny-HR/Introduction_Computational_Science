## "pycx_gui.py"
## Realtime Simulation GUI (originally from PyCX)
##
## Developed by:
## Chun Wong
## email@chunwong.net
##
## Revised by:
## Hiroki Sayama
## sayama@binghamton.edu
##
## Copyright 2012 Chun Wong & Hiroki Sayama
##
## Simulation control & GUI extensions
## Copyright 2013 Przemyslaw Szufel & Bogumil Kaminski
## {pszufe, bkamins}@sgh.waw.pl
##
## Revised by:
## Koen Koning, K.Koning@uva.nl
## Modifications to make the code compatible with the framework of the UvA
## course `Introduction Computational Science', 2014/2015
##      Python 3 support, GUI refinements, improved parameter support
##
## Minor revision by
## Dick van Albada, G.D.vanAlbada@uva.nl
## Added plt.show() to drawModel() to force actual display of the plot
##
## The matplotlib backend will be automatically selected based on your OS when
## this file is first imported. It is therefore important that matplotlib.pyplot
## imported *after* this file. A clean way do to this is to import pyplot
## locally in the draw function of your model only.

import sys

import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt

from tkinter import (Tk, StringVar, Frame, Label, Scale, Entry,
        Canvas, Scrollbar, Text, Checkbutton, BooleanVar, OptionMenu, YES, NO, LEFT, RIGHT, BOTH, TOP, SUNKEN, X,
        Y, W, WORD, NORMAL, DISABLED, HORIZONTAL, END)
from tkinter import ttk

# Plain tk.Button on macOS Aqua ignores highlightthickness/background/border
# styling and always draws its own bezel and focus ring. ttk.Button with a
# non-Aqua theme ('clam') actually obeys the style, so that is what removes
# the black box around every button, at the root, instead of papering over it.
_BUTTON_STYLE = 'White.TButton'


def _configure_button_style(root):
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure(_BUTTON_STYLE, background='#e6e6e6', foreground='black',
                     bordercolor='#b0b0b0', lightcolor='#e6e6e6',
                     darkcolor='#e6e6e6', focusthickness=0,
                     focuscolor='#e6e6e6', relief='raised', padding=(10, 8))
    style.map(_BUTTON_STYLE,
              background=[('disabled', '#f0f0f0'), ('active', '#d6d6d6')],
              foreground=[('disabled', 'gray50')])


def Button(master, **kwargs):
    """ttk.Button drop-in that keeps the old tk.Button keyword names."""
    kwargs.pop('highlightthickness', None)
    kwargs.pop('takefocus', None)
    kwargs.pop('default', None)
    kwargs.pop('activeforeground', None)
    kwargs.pop('height', None)
    disabled_fg = kwargs.pop('disabledforeground', None)
    state = kwargs.pop('state', None)
    kwargs.pop('foreground', None)
    btn = ttk.Button(master, style=_BUTTON_STYLE, **kwargs)
    if state is not None:
        btn.state(['disabled' if state == DISABLED else '!disabled'])
    if disabled_fg is not None:
        ttk.Style(master).map(_BUTTON_STYLE,
                               foreground=[('disabled', disabled_fg)])
    return btn

class GUI:
    def __init__(self, model, title='PyCX Simulator', interval=0, stepSize=1,
            param_gui_names=None, param_choices=None):
        self.model = model
        self.titleText = title
        self.timeInterval = interval
        self.stepSize = stepSize
        self.param_gui_names = param_gui_names
        if param_gui_names is None:
            self.param_gui_names = {}
        self.param_choices = param_choices or {}
        self.param_entries = {}
        self.statusStr = ""
        self.running = False
        self.modelFigure = None
        self.currentStep = 0

        self.initGUI()

    def initGUI(self):
        #create root window
        self.rootWindow = Tk()
        self.rootWindow.configure(background='white')
        _configure_button_style(self.rootWindow)
        self.statusText = StringVar(value=self.statusStr)
        self.setStatusStr("Simulation not yet started")

        self.rootWindow.wm_title(self.titleText)
        self.rootWindow.protocol('WM_DELETE_WINDOW', self.quitGUI)
        self.rootWindow.geometry('550x700')
        self.rootWindow.columnconfigure(0, weight=1)
        self.rootWindow.rowconfigure(0, weight=1)

        self.frameSim = Frame(self.rootWindow, background='white')

        self.frameSim.pack(expand=YES, fill=BOTH, padx=5, pady=5, side=TOP)
        self.status = Label(self.rootWindow, width=40, height=3, relief=SUNKEN,
                            bd=1, textvariable=self.statusText,
                            background='white', foreground='black')
        self.status.pack(side=TOP, fill=X, padx=1, pady=1, expand=NO)

        self.runPauseString = StringVar()
        self.runPauseString.set("Run")
        self.buttonRun = Button(self.frameSim, width=30, height=2,
                                textvariable=self.runPauseString,
                                command=self.runEvent,
                                foreground='black', activeforeground='black',
                                highlightthickness=0, takefocus=0,
                                default='disabled')
        self.buttonRun.pack(side=TOP, padx=5, pady=5)

        self.showHelp(self.buttonRun,
                      "Runs the simulation (or pauses the running simulation)")
        self.buttonStep = Button(self.frameSim, width=30, height=2,
                                 text="Step Once", command=self.stepOnce,
                                 foreground='black', activeforeground='black',
                                 highlightthickness=0, takefocus=0,
                                 default='disabled')
        self.buttonStep.pack(side=TOP, padx=5, pady=5)
        self.showHelp(self.buttonStep, "Steps the simulation only once")
        self.buttonReset = Button(self.frameSim, width=30, height=2,
                                  text="Reset", command=self.resetModel,
                                  foreground='black', activeforeground='black',
                                  highlightthickness=0, takefocus=0,
                                  default='disabled')
        self.buttonReset.pack(side=TOP, padx=5, pady=5)
        self.showHelp(self.buttonReset, "Resets the simulation")

        for param in self.model.params:
            var_text = self.param_gui_names.get(param, param)
            can = Canvas(self.frameSim, background='white',
                         highlightthickness=0, takefocus=0)
            lab = Label(can, width=25, height=1 + var_text.count('\n'),
                        text=var_text, anchor=W, takefocus=0,
                        background='white', foreground='black')
            lab.pack(side='left')
            val = getattr(self.model, param)
            if isinstance(val, bool):
                ent = BooleanVar(value=val)
                field = Checkbutton(can, variable=ent, width=12,
                                     background='white', foreground='black',
                                     activebackground='white',
                                     highlightthickness=0, takefocus=0)
            elif param in self.param_choices:
                ent = StringVar(value=str(val))
                field = OptionMenu(can, ent, *self.param_choices[param])
                field.configure(width=14, background='white',
                                foreground='black', activebackground='white',
                                highlightthickness=0, takefocus=0)
            else:
                field = Entry(can, width=11, background='white',
                               foreground='black', insertbackground='black',
                               highlightthickness=0, takefocus=0)
                ent = field
                ent.insert(0, str(val))
            field.pack(side='left')
            can.pack(side='top')
            self.param_entries[param] = ent
        if self.param_entries:
            self.buttonSaveParameters = Button(self.frameSim, width=50,
                    height=1, command=self.saveParametersCmd,
                    text="Save parameters to the running model", state=DISABLED,
                    foreground='black', activeforeground='black',
                    disabledforeground='gray30', highlightthickness=0,
                    takefocus=0, default='disabled')
            self.showHelp(self.buttonSaveParameters,
                    "Saves the parameter values.\n" +
                    "Not all values may take effect on a running model\n" +
                    "A model reset might be required.")
            self.buttonSaveParameters.pack(side='top', padx=5, pady=5)
            self.buttonSaveParametersAndReset = Button(self.frameSim, width=50,
                    height=1, command=self.saveParametersAndResetCmd,
                    text="Apply changes above & reset (click after changing strategies)",
                    foreground='black', activeforeground='black',
                    highlightthickness=0, takefocus=0,
                    default='disabled')
            self.showHelp(self.buttonSaveParametersAndReset,
                    "Saves the given parameter values and resets the model")
            self.buttonSaveParametersAndReset.pack(side='top', padx=5, pady=5)

        can = Canvas(self.frameSim, background='white', highlightthickness=0, takefocus=0)
        lab = Label(can, width=25, height=1, text="Step size ", justify=LEFT,
                anchor=W, takefocus=0, background='white', foreground='black')
        lab.pack(side='left')
        self.stepScale = Scale(can, from_=1, to=500, resolution=1,
                               command=self.changeStepSize, orient=HORIZONTAL,
                               width=25, length=150, background='white',
                               foreground='black')
        self.stepScale.set(self.stepSize)
        self.showHelp(self.stepScale,
                "Skips model redraw during every [n] simulation steps\n" +
                "Results in a faster model run.")
        self.stepScale.pack(side='left')
        can.pack(side='top')

        can = Canvas(self.frameSim, background='white', highlightthickness=0, takefocus=0)
        lab = Label(can, width=25, height=1,
                    text="Step visualization delay in ms ", justify=LEFT,
                    anchor=W, takefocus=0, background='white',
                    foreground='black')
        lab.pack(side='left')
        self.stepDelay = Scale(can, from_=0, to=max(2000, self.timeInterval),
                               resolution=10, command=self.changeStepDelay,
                               orient=HORIZONTAL, width=25, length=150,
                               background='white', foreground='black')
        self.stepDelay.set(self.timeInterval)
        self.showHelp(self.stepDelay, "The visualization of each step is " +
                                      "delays by the given number of " +
                                      "milliseconds.")
        self.stepDelay.pack(side='left')
        can.pack(side='top')

    def setStatusStr(self, newStatus):
        self.statusStr = newStatus
        self.statusText.set(self.statusStr)

    #model control functions
    def changeStepSize(self, val):
        self.stepSize = int(val)

    def changeStepDelay(self, val):
        self.timeInterval = int(val)

    def saveParametersCmd(self):
        for param, entry in self.param_entries.items():
            val = entry.get()
            if isinstance(getattr(self.model, param), bool):
                val = bool(int(val))
            setattr(self.model, param, val)
            # See if the model changed the value (e.g. clipping)
            new_val = getattr(self.model, param)
            if isinstance(new_val, bool):
                new_val = int(new_val)
                entry.set(bool(new_val))
            elif isinstance(entry, StringVar):
                entry.set(str(new_val))
            else:
                entry.delete(0, END)
                entry.insert(0, str(new_val))
        self.setStatusStr("New parameter values have been set")

    def saveParametersAndResetCmd(self):
        self.saveParametersCmd()
        self.resetModel()

    def runEvent(self):
        if not self.running:
            self.running = True
            self.rootWindow.after(self.timeInterval, self.stepModel)
            self.runPauseString.set("Pause")
            self.buttonStep.configure(state=DISABLED)
            if self.param_entries:
                self.buttonSaveParameters.configure(state=NORMAL)
                self.buttonSaveParametersAndReset.configure(state=DISABLED)
        else:
            self.stopRunning()

    def stopRunning(self):
        self.running = False
        self.runPauseString.set("Continue Run")
        self.buttonStep.configure(state=NORMAL)
        self.drawModel()
        if self.param_entries:
            self.buttonSaveParameters.configure(state=NORMAL)
            self.buttonSaveParametersAndReset.configure(state=NORMAL)

    def stepModel(self):
        if self.running:
            if self.model.step() is True:
                self.stopRunning()
            self.currentStep += 1
            self.setStatusStr("Step " + str(self.currentStep))
            self.status.configure(foreground='black')
            if (self.currentStep) % self.stepSize == 0:
                self.drawModel()
            self.rootWindow.after(int(self.timeInterval * 1.0 / self.stepSize),
                                  self.stepModel)

    def stepOnce(self):
        self.running = False
        self.runPauseString.set("Continue Run")
        self.model.step()
        self.currentStep += 1
        self.setStatusStr("Step " + str(self.currentStep))
        self.drawModel()
        if self.param_entries:
            self.buttonSaveParameters.configure(state=NORMAL)

    def resetModel(self):
        self.running = False
        self.runPauseString.set("Run")
        self.model.reset()
        self.currentStep = 0
        self.setStatusStr("Model has been reset")
        self.drawModel()

    def drawModel(self):
        if self.modelFigure is None:
            self.modelFigure = plt.figure()
            plt.ion()
        # plt.show() will cause the plot to be actually displayed
            plt.show()
        self.model.draw()
        
        # Tell matplotlib to redraw too. The darwin-version works with more
        # types of matplotlib backends, but seems to fail on some Linux
        # machines. Hence we use the TkAgg specific method when available.

        if sys.platform == 'darwin':
            self.modelFigure.canvas.manager.show()
        else:
            self.modelFigure.canvas.manager.window.update()

    def start(self):
        if self.model.step.__doc__:
            self.showHelp(self.buttonStep, self.model.step.__doc__.strip())

        self.model.reset()
        self.drawModel()
        self.rootWindow.mainloop()

    def quitGUI(self):
        plt.close('all')
        self.rootWindow.quit()
        self.rootWindow.destroy()

    def showHelp(self, widget, text):
        def setText(self):
            self.statusText.set(text)
            self.status.configure(foreground='navy')

        def showHelpLeave(self):
            self.statusText.set(self.statusStr)
            self.status.configure(foreground='black')
        widget.bind("<Enter>", lambda e: setText(self))
        widget.bind("<Leave>", lambda e: showHelpLeave(self))
