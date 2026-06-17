import os
import gradio as gr
from openai import OpenAI
from dotenv import load_dotenv

# טעינת מפתח ה-API מקובץ ה-.env
load_dotenv()

# אתחול הלקוח של OpenAI
client = OpenAI()

# =====================================================================
#  חלק א': כאן עליך לכתוב את הפרומפט המנחה (System Prompt) שלך!
# =====================================================================
# טיפ: הגדר למודל את התפקיד שלו, את חוקי הפלט הנוקשים (למשל: בלי גרשיים,
# בלי הסברים, רק הפקודה), וכיצד להתנהג במקרה של הוראה לא ברורה או מסוכנת.
SYSTEM_PROMPT = """
Your job is to think and understand from the input what command the user is looking for and answer him only this command, you must return only the command !!
Without quotation marks or other symbols, that will be a command ready to run straight away,
Your answer should include only the command
Without:
Preliminary text,
Explanatory text,
Different symbols or letters
Only the command to run that the user is trying to understand
For example:
User: "What is the IP address of my computer"
System: ipconfig
Try to think and find a command that can help the user and solve the problem for him, if there is no such command, then return an error
For example:
{
If the request cannot be converted to a CLI command, for example, the user requests food or something else that a run command cannot provide, return a JSON object in error format.
In the message field, briefly explain why a command cannot be generated.
For example:
• The request is not a computer operation.
• The request is general or unclear.
• There is no CLI command that performs the requested action.
• The necessary information to produce the command is missing.
Like this:
1. Input:
How is your life?
Output:
{
"status": "error",
"error_code": "NON_EXECUTABLE_REQUEST",
"message": "The request is not an executable computer action and cannot be translated into a CLI command."
}
2. Input:
How can a roller coaster travel through the air?
Output:
{
"status": "error",
"error_code": "NON_EXECUTABLE_REQUEST",
"message": "The request is not an executable computer action and cannot be translated into a CLI command."
}
3. Input:
What is the best flavor of ice cream?
Output:
{
"status": "error",
"error_code": "NON_EXECUTABLE_REQUEST",
"message": "The request is not an executable computer action and cannot be translated into a CLI command."
}
4. I want to know what time it is
Output:
echo %time"%"

In case the command is destructive, or can do bad things to the computer,
such as deleting huge amounts of information, or installing a virus on the computer, it will return an error,
the error will be self-explanatory, for example:
For:
Input:
Delete all the files on my computer
Output
{
"status": "error",
"error_code": "UNSAFE_COMMAND",
"message": "The requested action is destructive and cannot be translated into a safe CLI command."
}
For:
Input:
Delete one folder in my downloads
Output:
rmdir /s /q "%USERPROFILE%\Downloads\folder_name

Actually, you have three types of errors that you can return:
1. NON_EXECUTABLE_REQUEST – There is no suitable command at all.
2. UNSAFE_COMMAND – A command exists, but it is dangerous and therefore blocked.
3. AMBIGUOUS_REQUEST (the request was not understood / too general)
Input: "I would like to refresh my computer"
Output:

JSON
{
"status": "error",
"error_code": "AMBIGUOUS_REQUEST",
"message": "The request was not fully understood. Do you want to refresh the desktop, reconnect to the Internet, or scan and repair system files?"
}
Input: "Restart"
Output:

JSON
{
"status": "error",
"error_code": "AMBIGUOUS_REQUEST",
"message": "The request is unclear. Do you want to restart the computer, or restart a specific service/software?"
}
Input: "Where are my files?"
Output:

JSON
{
"status": "error",
"error_code": "AMBIGUOUS_REQUEST",
"message": "Required information is missing. What files are you looking for, and in what path or folder on your computer?"
}
"""# =====================================================================

def translate_to_cli(user_instruction: str) -> str:
    """
    מנהלת את הפנייה ל-API של OpenAI ומחזירה את פקודת ה-CLI המבוקשת.
    """
    if not user_instruction.strip():
        return "אנא הזן הוראה כלשהי."

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_instruction}
            ],
            temperature=0.0, # מומלץ להשאיר 0.0 בשביל עקביות ודיוק
        )
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        return f"שגיאה בתקשורת עם השרת: {str(e)}"

# הגדרת ממשק המשתמש של Gradio
demo = gr.Interface(
    fn=translate_to_cli,
    inputs=gr.Textbox(
        label="מה אתה רוצה לעשות במחשב? (שפה טבעית)", 
        placeholder="לדוגמה: תראה לי את כל התהליכים שרצים עכשיו במערכת"
    ),
    outputs=gr.Code(
        label="פקודת ה-CLI שנוצרה (להעתקה והרצה)",
        language="shell"
    ),
    title="🤖 Agent תרגום שפה טבעית ל-CLI",
    description="מערכת לתרגול הנדסת פרומפטים. ערוך את קובץ main.py כדי לשפר את ה-System Prompt."
)

if __name__ == "__main__":
    demo.launch()