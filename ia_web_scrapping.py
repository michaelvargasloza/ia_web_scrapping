import os
import requests
import google.generativeai as genai
from bs4 import BeautifulSoup

import requests
from bs4 import BeautifulSoup
import warnings
from urllib3.exceptions import InsecureRequestWarning

API_KEY = "AIzaSyCMLwn9stgkXonGFDyG3SGOmg4wfm5RwTI"

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

def get_provider_1():
    url = 'https://www.entel.bo/HogarInternetFibra'

    warnings.simplefilter("ignore", InsecureRequestWarning)

    response = requests.get(url, verify=False)

    planes = []  # Lista para guardar resultados

    if response.status_code == 200:
        html_content = response.content
        soup = BeautifulSoup(html_content, 'html.parser')

        cards = soup.find_all('div', class_='col-md-4 mb-4')

        for card in cards:
            try:
                nombre_tag = card.find('b')
                nombre_plan = nombre_tag.get_text(strip=True) if nombre_tag else "No encontrado"

                precio_tag = card.find('h2')
                precio = precio_tag.get_text(strip=True) if precio_tag else "No encontrado"

                velocidad_tag = card.find('span', class_='text-center price h1 mb-0')
                velocidad = velocidad_tag.get_text(strip=True).replace("\n", "") if velocidad_tag else "No encontrado"

                if "Mbps" in velocidad:
                    # Guardar en la lista como diccionario
                    planes.append({
                        "nombre": nombre_plan,
                        "velocidad": velocidad,
                        "precio": precio
                    })

            except Exception as e:
                print(f"Error procesando un plan: {e}")

    else:
        print("Error al acceder a la página:", response.status_code)

    return planes

def get_provider_2():
    url = 'https://www.axsbolivia.com/axs-net/'

    warnings.simplefilter("ignore", InsecureRequestWarning)
    response = requests.get(url, verify=False)

    planes = []  # Lista para guardar resultados

    if response.status_code == 200:
        html_content = response.content
        soup = BeautifulSoup(html_content, 'html.parser')

        plans = soup.find_all('div', class_='elementor-element', attrs={'data-element_type': 'container'})

        for plan in plans:
            try:
                velocidad_tag = plan.find('h1', class_='elementor-heading-title elementor-size-default')
                unidad_tag = plan.find('h3', class_='elementor-image-box-title')

                velocidad = velocidad_tag.get_text(strip=True) if velocidad_tag else "No encontrado"
                unidad = unidad_tag.get_text(strip=True) if unidad_tag else ""

                if "MBPS" in unidad.upper():
                    precio_mensual = "No encontrado"
                    precio_mensual_tag = plan.find_next('p', string=lambda t: t and "TARIFA MENSUAL" in t.upper())
                    if precio_mensual_tag:
                        precio_h1_mes = precio_mensual_tag.find_next('h1')
                        if precio_h1_mes:
                            precio_mensual = "Bs " + precio_h1_mes.get_text(strip=True) + ".00"

                    planes.append({
                        "velocidad": velocidad + " Mbps", # Asumimos que la unidad es Mbps
                        "precio": precio_mensual
                    })

            except Exception as e:
                print(f"Error procesando un plan: {e}")

    else:
        print("Error al acceder a la página:", response.status_code)

    return planes

def get_provider_3():
    url = 'https://www.tigo.com.bo/internet#internet'  # Ajusta si tienes la URL exacta del sitio Tigo

    warnings.simplefilter("ignore", InsecureRequestWarning)
    response = requests.get(url, verify=False)

    planes = []  # Lista para guardar resultados

    if response.status_code == 200:
        soup = BeautifulSoup(response.content, 'html.parser')

        cards = soup.find_all('ml-card-product')

        for card in cards:
            try:
                nombre_tag = card.find('h2', class_='title')
                nombre_plan = nombre_tag.get_text(strip=True) if nombre_tag else "No encontrado"

                velocidad_tag = card.find('h3', class_='title')
                velocidad = velocidad_tag.get_text(strip=True) if velocidad_tag else "No encontrado"

                precio_tag = card.find('span', class_='is-size-7 d-block')
                precio = precio_tag.get_text(strip=True) if precio_tag else "No encontrado"

                if "Mbps" in velocidad:
                    planes.append({
                        "nombre": nombre_plan,
                        "velocidad": velocidad,
                        "precio": precio
                    })

            except Exception as e:
                print(f"Error procesando un plan: {e}")

    else:
        print(f"Error al acceder a la página: {response.status_code}")

    return planes

def analyze_plans(planes_entel, planes_axs, planes_tigo):
    texto_entel = "\n".join([f"Nombre: {p.get('nombre', 'N/A')}, Precio: {p.get('precio', 'N/A')}, Velocidad: {p.get('velocidad', 'N/A')}" for p in planes_entel])
    texto_axs = "\n".join([f"Velocidad: {p.get('velocidad', 'N/A')}, Precio: {p.get('precio', 'N/A')}" for p in planes_axs])
    texto_tigo = "\n".join([f"Nombre: {p.get('nombre', 'N/A')}, Precio: {p.get('precio', 'N/A')}, Velocidad: {p.get('velocidad', 'N/A')}" for p in planes_tigo ])

    prompt = f"""
    Analiza los siguientes planes de internet de tres proveedores diferentes (Entel, AXS y Tigo).
    Para cada plan, considera el precio, la velocidad y los beneficios adicionales cuando estén disponibles.

    Proveedor Entel:
    {texto_entel}

    Proveedor AXS:
    {texto_axs}

    Proveedor Tigo:
    {texto_tigo}

    Basándote en el costo-beneficio, desde el más barato al más caro, selecciona y lista un top 5 de los mejores planes entre todos, del más barato al más caro.
    Indica claramente el proveedor, nombre del plan, velocidad y precio en la lista final. Cabe destacar que los planes de AXS no tienen nombre, por lo que solo
    se indicará la velocidad y el precio, así mismo, indicar que el usuario debe averiguar personalmente referencias de estos proveedores ya que, en el caso de AXS,
    es la única empresa que te garantiza arriba de un 90% de la velocidad del plan, que sea breve y concreto.
    """

    # Solicitar la generación al modelo Gemini
    respuesta = model.generate_content(prompt)
    return respuesta.text

planes_entel = get_provider_1()
#print(planes_entel)
#print("-------------------")
planes_axs = get_provider_2()
#print(planes_axs)
#print("-------------------")
planes_tigo = get_provider_3()
#print(planes_tigo)
#print("-------------------")
top_plans = analyze_plans(planes_entel, planes_axs, planes_tigo)

print("Top 5 mejores planes según Gemini:\n")
print(top_plans)