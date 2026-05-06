import requests
import csv
import pandas as pd
import matplotlib.pyplot as plt

class Client:
    def __init__(self):
        self.url_sql = "http://localhost:8080/articles"
        self.url_mongo = "http://localhost:8081/articles"
        self.output_file = "inventory.csv"
        self.data_sql = []
        self.data_mongo = []
        self.all_products = []
        self.headers = ["id", "name", "price"]

    def get_data(self, url):
        try:
            response = requests.get(url)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error al conectar con {url}: Código {response.status_code}")
                return []
        except Exception as e:
            print(f"No se pudo conectar al servidor en {url}: {e}")
            return []

    def collect_all_data(self):
        print("--- Consultando bases de datos ---")
        self.data_sql = self.get_data(self.url_sql)
        self.data_mongo = self.get_data(self.url_mongo)
        self.all_products = self.data_sql + self.data_mongo
        return self.all_products

    def ask_for_suppliers(self):
        if not self.all_products:
            return
        opcion = input("¿Deseas agregar la columna 'supplier' a los productos? (si/no): ").lower().strip()
        if opcion == "si":
            self.headers.append("supplier")
            sup_mongo = input("Introduce el proveedor 1 (mongo): ")
            sup_sql = input("Introduce el proveedor 2 (postgresql): ")
            for product in self.data_mongo:
                product['supplier'] = sup_mongo
            for product in self.data_sql:
                product['supplier'] = sup_sql
            self.all_products = self.data_mongo + self.data_sql
            print("\nProveedores asignados correctamente.")
        else:
            print("No se agregará la columna 'supplier'.")

    def generate_csv(self):
        if not self.all_products:
            print("No hay datos para generar el CSV.")
            return
        try:
            with open(self.output_file, mode='w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=self.headers, extrasaction='ignore')
                writer.writeheader()
                for product in self.all_products:
                    writer.writerow(product)
            print(f"\n¡Éxito! Archivo '{self.output_file}' creado con {len(self.all_products)} registros.")
        except Exception as e:
            print(f"Error al escribir el archivo CSV: {e}")

    # MOVIMOS LA FUNCIÓN ADENTRO DE LA CLASE COMO MÉTODO
    def create_graph(self):
        try:
            # 1. Leer el archivo CSV
            df = pd.read_csv(self.output_file)

            # 2. Definir los ejes (Cambiamos 'articles' por 'name' que es el real en tu CSV)
            x = df["name"]
            y = df["price"]

            # 3. Crear la gráfica
            plt.figure(figsize=(10, 6))
            plt.bar(x, y, color='skyblue', label="Price per product") # Usamos barras para que se vea mejor

            # 4. Personalizar etiquetas y título
            plt.xlabel("Product Name")
            plt.ylabel("Price")
            plt.title("Inventory Price Analysis")
            plt.xticks(rotation=45) # Rotamos nombres para que no se amontonen
            plt.legend()
            plt.grid(axis='y', linestyle='--', alpha=0.7)

            # 5. Mostrar y guardar la imagen
            plt.tight_layout()
            plt.savefig("grafica.png", dpi=300)
            print("Gráfica generada y guardada como 'grafica.png'")
            plt.show()
        except Exception as e:
            print(f"Error al generar la gráfica: {e}")

if __name__ == "__main__":
    client = Client()
    # 1. Obtener los datos de las fuentes
    client.collect_all_data()
    # 2. Asignar proveedores globales (uno por DB)
    client.ask_for_suppliers()
    # 3. Crear el CSV final
    client.generate_csv()

    client.create_graph()

    #T03-P02