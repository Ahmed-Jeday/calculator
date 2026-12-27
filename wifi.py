import os
import re

def wifipass():
   def get_wlans():
      data = os.popen("netsh wlan show profiles").read()
      wifi = re.compile(r"All User Profile\s*:.(.*)") # Ajout du 'r' pour raw string (bonne pratique)
      return wifi.findall(data)

   def get_pass(network):
      try:
         wlan = os.popen("netsh wlan show profile "+str(network.replace(" ","*"))+" key=clear").read()
         pass_regex = re.compile(r"Key Content\s*:.(.*)")
         return pass_regex.search(wlan).group(1)
      except:
         return " "

   with open("wifi.txt", "w") as f: 
       for wlan in get_wlans():
           f.write("-----------\n"+" SSID : "+wlan + "\n Password : " + get_pass(wlan))


if __name__ == "__main__":
  
    wifipass()
