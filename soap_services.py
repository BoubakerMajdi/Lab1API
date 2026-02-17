from spyne import Application, rpc, ServiceBase, Integer, Unicode, Float, Iterable
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
from wsgiref.simple_server import make_server
from models import SessionLocal, Product


class InventoryService(ServiceBase):

    @rpc(Integer, Unicode, Integer, Float, _returns=Unicode)
    def CreateProduct(ctx, id: int, name: str, quantity: int, price: float):
        if quantity < 0 or price < 0:
            return "Error: quantity and price must be >= 0"

        session = SessionLocal()
        try:
            if session.query(Product).filter(Product.id == id).first():
                return f"Error: Product with ID {id} already exists"
            product = Product(id=id, name=name, quantity=quantity, price=price)
            session.add(product)
            session.commit()
            return "Product created successfully"
        except Exception as e:
            session.rollback()
            return f"Error: {str(e)}"
        finally:
            session.close()

    @rpc(Integer, _returns=Unicode)
    def GetProduct(ctx, id: int):
        session = SessionLocal()
        product = session.query(Product).filter(Product.id == id).first()
        session.close()
        if not product:
            return f"Product with ID {id} not found"
        return f"ID: {product.id}, Name: {product.name}, Qty: {product.quantity}, Price: {product.price}"

    @rpc(Integer, Unicode(nillable=True), Integer(nillable=True), Float(nillable=True), _returns=Unicode)
    def UpdateProduct(ctx, id: int, name: str = None, quantity: int = None, price: float = None):
        session = SessionLocal()
        product = session.query(Product).filter(Product.id == id).first()
        if not product:
            session.close()
            return f"Product with ID {id} not found"

        if quantity is not None and quantity < 0:
            session.close()
            return "Error: quantity must be >= 0"
        if price is not None and price < 0:
            session.close()
            return "Error: price must be >= 0"

        if name is not None:
            product.name = name
        if quantity is not None:
            product.quantity = quantity
        if price is not None:
            product.price = price

        try:
            session.commit()
            return "Product updated successfully"
        except Exception as e:
            session.rollback()
            return f"Error: {str(e)}"
        finally:
            session.close()

    @rpc(Integer, _returns=Unicode)
    def DeleteProduct(ctx, id: int):
        session = SessionLocal()
        product = session.query(Product).filter(Product.id == id).first()
        if not product:
            session.close()
            return f"Product with ID {id} not found"

        try:
            session.delete(product)
            session.commit()
            return "Product deleted successfully"
        except Exception as e:
            session.rollback()
            return f"Error: {str(e)}"
        finally:
            session.close()


app = Application(
    [InventoryService],
    tns='spyne.inventory.soap',
    in_protocol=Soap11(validator='lxml'),
    out_protocol=Soap11()
)

wsgi_app = WsgiApplication(app)


if __name__ == '__main__':
    print("SOAP Server running at http://127.0.0.1:8000")
    print("WSDL: http://127.0.0.1:8000/?wsdl")
    server = make_server('0.0.0.0', 8000, wsgi_app)
    server.serve_forever()