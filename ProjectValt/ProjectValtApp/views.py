from django.shortcuts import render
from .models import UploadReportForm,Domian
from .forms import UploadingForm
from django.views.generic import ListView
from django.core.paginator import Paginator

# def index(request):
#     return render(request,'home.html')

################################################ U P L O A D    F O R M #############################################
#####################################################################################################################

def upload_form(request):
    if request.method == 'POST':
        form = UploadingForm(request.POST, request.FILES)
        if form.is_valid():
            upload_form = form.save()
            return render(request,'upload_form_success.html')  
    else:
        form = UploadingForm()
    return render(request, 'Upload_form.html', {'form': form})

# class TrendingProjectView(ListView):
#     model = UploadReportForm
#     template_name = 'home.html'
#     context_object_name = 'projects'
#     def get_queryset(self):
#         return self.model.objects.order_by('-id')[:4]

# class DomianListView(ListView):
#     model=Domian
#     template_name='home.html'
#     context_object_name='domains'

# class ProjectListView(ListView):
#     model=UploadReportForm
#     template_name = 'home.html'
#     context_object_name = 'projectss'


class ProjectListView(ListView):
    model=UploadReportForm
    template_name = 'allpage.html'
    context_object_name = 'projectss'


class CombinedView(ListView):
    template_name = 'home.html'
    
    def get_queryset(self):
        return UploadReportForm.objects.none()  # empty queryset ,return Domian.objects.none() 

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)  ## to extract content from class
        
        #displaying the latest 4 uploaded projects.
        context['projects'] = UploadReportForm.objects.order_by('-id')[:4]

        # displaying all projects
        # context['projectss'] = UploadReportForm.objects.all('')[:6]
        context['projectss'] = UploadReportForm.objects.order_by('?')[:6]
        
        
        # display all the domains registered
        context['domains'] = Domian.objects.all() 
        
        return context

# displaying the project register with the domians
def register_with_domain(request,domain_id):
    domains=Domian.objects.get(id=domain_id)
    projects=domains.projects.all()
    return render(request,'domaindetailview.html',{'domains':domains,'projects':projects})


##################################  S E A R C H      F U N C T I O N  ######################################
############################################################################################################
import spacy
from PyPDF2 import PdfReader
from django.shortcuts import render

def search(request):
    if request.method == 'POST':
        query = request.POST.get('query')
        nlp = spacy.load("en_core_web_sm")  # the model fro NLP

        # Preprocess query text
        doc_query = nlp(query)
        tokens_query = [token.lemma_ for token in doc_query if not token.is_stop]

        # geeting  PDF files from the model
        pdf_files = UploadReportForm.objects.all()

        # Processing the  pdf  content 
        results = []
        for pdf_file in pdf_files:
            with open(pdf_file.report.path, 'rb') as f:
                reader = PdfReader(f)

                num_pages = min(len(reader.pages), 8)  ############

                text = ""
                for page_num in range(num_pages):  ##########
                # for page in reader.pages:
                    page = reader.pages[page_num]
                    text += page.extract_text()

                # Preprocess pdf content
                doc_pdf = nlp(text)
                tokens_pdf = [token.lemma_ for token in doc_pdf if not token.is_stop]

                # Calculate similarity by calling similarity function
                similarity = calculate_similarity(tokens_query, tokens_pdf)

                #  None values
                if similarity is not None:
                    # results.append((pdf_file.id, similarity))
                    # results.append((pdf_file.id, pdf_file.title, similarity))
                    results.append((similarity,pdf_file.id, pdf_file.title))

        
        # results.sort(key=lambda x: x[1] if x[1] is not None else float('-inf'),reverse=True)
        results.sort(reverse=True)

        return render(request, 'search-result.html', {'results': results,'query': query})

    return render(request, 'search-form.html')

# FUNCTION FOR SIMILARITY CALCULATION
def calculate_similarity(tokens_query, tokens_pdf):
    try:
        # Converting the  token lists to sets for intersection and union
        query_set = set(token.lower() for token in tokens_query)
        pdf_set = set(token.lower() for token in tokens_pdf)

        # Calculating the Jaccard similarity
        intersection = query_set.intersection(pdf_set)
        union = query_set.union(pdf_set)
        if len(union) == 0:
            return 0
        similarity_score = len(intersection) / len(union)
       
        if similarity_score >0:
            return similarity_score
        
    except Exception as e:
        print(f"Error calculating similarity: {e}")
        return None

#######################################  C O N T E N T   E X T R A C T I O N  ############################################
##########################################################################################################################

import fitz


def extract_pdf_content_by_report_id(request, report_id):
 
  try:
    # Retrieve the reports by id
    report_form = UploadReportForm.objects.get(pk=report_id)

    # Checking for repoer availability
    if not report_form.report:
      return render(request, 'error.html', {'message': 'No report found for this ID.'})

    # getting the report path
    pdf_path = report_form.report.path

    # heading name for extraction 
    specific_headings = ["INTRODUCTION", "ABSTRACT", "CONCLUSION", "FUTURE ENHANCEMENT","1.1 INTRODUCTION","IMPLEMENTATION","Introduction:","Traffic Analyser"]

    # calling function for extraction
    content_dict = extract_pdf_content_by_headings(pdf_path, specific_headings)

    # context to template
    context = {'content_dict': content_dict, 'report_form': report_form}

    return render(request, 'report_content.html', context)

  except UploadReportForm.DoesNotExist:
    return render(request, 'error.html', {'message': 'Report not found for this ID.'})


def extract_pdf_content_by_headings(pdf_path, specific_headings):

    doc = fitz.open(pdf_path)
    content_dict = {}

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text")
        lines = text.split('\n')

        current_heading = None
        for line in lines:
            line = line.strip()
            if line:
                if line.isupper() or line.startswith("Heading"):
                    current_heading = line
                    if current_heading in specific_headings:
                        content_dict[current_heading] = []
                elif current_heading and current_heading in specific_headings:
                    content_dict[current_heading].append(line)

    doc.close()
    return content_dict


############################################ S U M M A R I Z E R ###########################################################
############################################################################################################################

# def summarize_view(request, report_id):
#     try:
#         # RETRIVING THE REPORT 
#             uploaded_file = UploadReportForm.objects.get(pk=report_id)
#             pdf_path = uploaded_file.report.path

#         # CALLING THE FUNCTION FOR SUMARY
#             summary = summarize_pdf(pdf_path, gemini_api_key)
#             if summary:
#                 return render(request, 'summary.html', {'summary': summary,'report_id':report_id})
#             else:
#                 return render(request, 'error_template.html', {'error_message': 'Failed to generate summary'})
#     except UploadReportForm.DoesNotExist:
#         return render(request, 'error_template.html', {'error_message': 'Report not found'})
   
# import os
# from langchain_core.prompts import PromptTemplate
# from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
# from langchain.chains.summarize import load_summarize_chain
# from langchain.text_splitter import RecursiveCharacterTextSplitter
# from PyPDF2 import PdfReader
# import os
# from dotenv import load_dotenv

# load_dotenv()

# # THE CREDENTIALS FOR ACCSSING THE LLM MODEL
# gemini_api_key = os.getenv("GEMINI_API_KEY")

# #FUNCTION FOR SUMMARIZE THE PDF
# def summarize_pdf(pdf_path, api_key):
#     try:
#         # Read text from PDF
#         text = ''
#         pdfreader = PdfReader(pdf_path)
#         for page in pdfreader.pages:
#             content = page.extract_text()
#             if content:
#                 text += content

#         # Initialize LLM 1.5-FLASH MODEL FOR TEXT WOKR
#         # llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", api_key=api_key)
#         llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash",  api_key=api_key)

#         # Split text BY USNIG RECURSIVE ALGORITHM
#         text_splitter = RecursiveCharacterTextSplitter(chunk_size=10000, chunk_overlap=20)
#         chunks = text_splitter.create_documents([text])

#         # USING THE summarization chain
#         chain = load_summarize_chain(llm, chain_type='map_reduce', verbose=False)

#         # SumMARY
#         summary = chain.run(chunks)
#         line_count = summary.count('\n') + 1
#         print("Number of lines in the summary:", line_count)
#         return summary

#     except Exception as e:
#         print(f"An error occurred: {str(e)}")
#         return None



########################################### T R A N S F O R M E R S   S U M M A R I Z E R #################################################
###########################################################################################################################################
from django.shortcuts import render
# from .models import PdfDocument
from django.http import JsonResponse
from transformers import BartForConditionalGeneration, BartTokenizer
import pdfplumber

model_name = "facebook/bart-large-cnn"
model = BartForConditionalGeneration.from_pretrained(model_name)
tokenizer = BartTokenizer.from_pretrained(model_name)

def extract_text_from_pdf(pdf_file):
    text = ""
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages[4:]:
            text += page.extract_text()
    return text

def summarize_pdf(request,report_id):

    uploaded_file=UploadReportForm.objects.get(pk=report_id)
    pdf_file = uploaded_file.report.path

    # Extract text from the PDF
    text = extract_text_from_pdf(pdf_file)

    # Generate a summary using the Seq2Seq model

    inputs = tokenizer(text, return_tensors="pt", max_length=1024, truncation=True)
    summary_ids = model.generate(inputs["input_ids"], max_length=200, min_length=150, length_penalty=2.0, num_beams=4, early_stopping=True)
    summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)

    sentences = summary.split(". ")
    points = "\n".join([f".{sentence}" for sentence in sentences])

    return render(request, 'summary.html', {'summary': points})

    # return render(request, 'uploads.html')

####################################### C H A T   W I T H    P D F ###############################################################
##################################################################################################################################

from django.shortcuts import render

# Create your views here.
import torch
from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from langchain.llms import LlamaCpp
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain
from django.shortcuts import render
# from .models import PDFDocument


def initialize_model():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    pdf_document = UploadReportForm.objects.get(pk=3)  # Replace '1' with the actual ID
    pdf_path = pdf_document.report.path  # Get the path to the uploaded file

    loader = PyPDFLoader(file_path=pdf_path)
    # loader = PyPDFLoader(file_path="templates/Sachin.pdf")
    data = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=10000, chunk_overlap=200)
    text_chunks = text_splitter.split_documents(data)

    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2", model_kwargs={"device": device})

    vector_store = Chroma.from_documents(text_chunks, embeddings)

    llm_answer_gen = LlamaCpp(
        streaming=True,
        model_path=r"C:\Users\abhis\Desktop\Final_Project_valt\ProjectValt\ProjectValtApp\model\mistral-7b-openorca.Q4_0.gguf",
        temperature=0.75,
        top_p=1,
        f16_kv=True,
        verbose=False,
        n_ctx=4096
    )

    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
    answer_gen_chain = ConversationalRetrievalChain.from_llm(llm=llm_answer_gen, retriever=vector_store.as_retriever(),
                                                            memory=memory)

    return answer_gen_chain


answer_gen_chain = initialize_model()


def index(request):
    if request.method == 'POST':
        user_input = request.POST.get('question')
        if user_input.lower() == 'q':
            return render(request, 'chat_with_pdf.html', {'message': 'Exiting...' })
        try:
            answers = answer_gen_chain.run({"question": user_input})
            return render(request, 'chat_with_pdf.html', {'question': user_input, 'answer': answers})
        except Exception as e:
            return render(request, 'chat_with_pdf.html', {'error': str(e)})
    else:
        return render(request, 'chat_with_pdf.html')