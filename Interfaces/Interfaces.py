from abc import ABC, abstractmethod

class InterUiInteractionPostProcessing(ABC):


    @abstractmethod
    def single_slot_collection(self):
        pass

    @abstractmethod
    def select_output_folder(self):
        pass

    @abstractmethod
    def select_input_folder(self):
        pass

    @abstractmethod
    def testButton(self):
        pass

    @abstractmethod
    def visible_calendar(self):
        pass

    @abstractmethod
    def show_selected_date(self):
        pass

    @abstractmethod
    def update_run_state(self):
        pass


    @abstractmethod
    def message_display(self,*args):
        pass

    @abstractmethod
    def popUpJudgeMent(self, popUpReaction):
        pass



class InterDriverPostProccessing:

    @abstractmethod
    def test(self):
        pass

    @abstractmethod
    def metaScan_tragger(self,*args):
        pass

    @abstractmethod
    def check_recording_in_metadata(self,*args):
        pass

    @abstractmethod
    def sampaling_tragger(self,*args):
        pass


    @abstractmethod
    def bista_tragger(self,*args):
        pass

    @abstractmethod
    def folder_file_transfer_creater_tragger(self,*args):
        pass

    @abstractmethod
    def zipping_trigger(self,*args):
        pass
