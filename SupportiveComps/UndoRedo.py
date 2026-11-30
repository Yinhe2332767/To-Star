"""A custom implementation of undo logic"""
from SupportiveComps.SecondCheck import *

# self: 
# +BackgroundShadow()
#   bgs.undoStack
#   bgs.redoStack
# In BG: 
#   In any cmd: 
#       When exec, log a cmd to self.undoStack as [name, iniParams, afterParams]
#       When Ctrl+Z, compile run inverse fc of name with afterParams -> iniParams, add the cmd to redoStack
#       When Ctrl+Y, compile run the fc of name with iniParams -> afterParams
# In BGS: 
#   Inverse Fc: inverse graphic op, inverse lists/dicts op

class UndoRedo(): 
    def __init__(self, cmdToFcUndo, cmdToFcRedo, MAX_STACK_L=1000, safeMode=True, noparam=False, debugPrt=False) -> None:
        """Constructs an undo (and redo) stack that logs commands via self.addToUndo().  

        When self.undo() is called, pops the last command in self.undoStack and execute the corresponding function, assuming function call is cmdToFcUndo[self.UndoStack[-1][0]](self.undoStack[-1][1]), 
        then add command back to self.redoStack. If the function returns anything else then None, will use that to replace params (self.undoStack[-1][1]).  
        
        When self.redo() is called, does the same thing except uses cmdToFcRedo instead. 

        Each command is assumed to be in [cmd_title, params], where cmd_title is used to identify which function to call, and params are passed into that function.
        If noparam is set True, will call only cmd(). In this case, cmd will simply be cmd_title itself. 
        
        safeMode try-catches dict read for cmdToFcs (should attempt to eliminate in final version cause try is slow)
        
        If debugPrt, will print out all undo redo commands.
        """
        self.undoStack = []
        self.redoStack = []
        self.cmdToFcU = cmdToFcUndo
        self.cmdToFcR = cmdToFcRedo
        self.safeMode = safeMode
        self.MAX_STACK_L = MAX_STACK_L
        self.noparam = noparam
        self.prt = debugPrt

    def checkStack(self): 
        """Prints warning when stack is getting too long"""
        if len(self.undoStack) + len(self.redoStack) > self.MAX_STACK_L: 
            SecondCheckBox(getLangVar('warning_undo_stack_overflow_1')+str(self.MAX_STACK_L)+getLangVar('warning_undo_stack_overflow_2'),full_info=True)
    
    def addToUndo(self, cmd):
        """cmd in [exec_fc, params1, params2, ...]. Refer to each inverse function to see details about params. 
        
        Things like copy only or cut only is implemented in esc and should be handled another way."""
        self.undoStack.append(cmd)
        self.redoStack = []
        self.checkStack()

    def undo(self): 
        """Moves the tail of self.undoStack to self.redoStack, and execute the corresponding inverse function. 
        
        Does nothing when self.undoStack is empty."""
        if len(self.undoStack) <= 0: return
        lastCmd = self.undoStack.pop()
        if self.prt: print(f'Undo command = {lastCmd}')
        mtd = idleFc
        if self.safeMode: 
            try: 
                if self.noparam: mtd = self.cmdToFcU[lastCmd]
                else: mtd = self.cmdToFcU[lastCmd[0]]
            except: pass
        else: 
            if self.noparam: mtd = self.cmdToFcU[lastCmd]
            else: mtd = self.cmdToFcU[lastCmd[0]]
        if self.noparam: mtd()
        else:
            rp = mtd(lastCmd[1])
            if rp is not None: lastCmd[1] = rp
        self.redoStack.append(lastCmd)

    def redo(self): 
        """Removes and returns the last cmd in self.redoStack
        
        Does nothing & return None when self.redoStack is empty"""
        if len(self.redoStack) <= 0: return None
        lastCmd = self.redoStack.pop()
        if self.prt: print(f'Redo command = {lastCmd}')
        mtd = idleFc
        if self.safeMode: 
            try: 
                if self.noparam: mtd = self.cmdToFcR[lastCmd]
                else: mtd = self.cmdToFcR[lastCmd[0]]
            except: pass
        else: 
            if self.noparam: mtd = self.cmdToFcR[lastCmd]
            else: mtd = self.cmdToFcR[lastCmd[0]]
        if self.noparam: mtd()
        else:
            rp = mtd(lastCmd[1])
            if rp is not None:
                lastCmd[1] = rp
        self.undoStack.append(lastCmd)

    def clearRedo(self): 
        """Dump all commands in self.redoStack"""
        self.redoStack = []

    def clearUndo(self): 
        """Dump all commands in self.redoStack"""
        self.undoStack = []

    def clearStacks(self): 
        """Dump all commands in both stacks"""
        self.clearRedo()
        self.clearUndo()
    