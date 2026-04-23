from flask import request, url_for
import math

def paginate(query, model, page=1, size=10, cursor_field='created_at'):
    """
    Standardizes pagination across the API.
    Uses created_at for cursor-based ordering and offset for page numbering.
    """
    total = query.count()
    total_pages = math.ceil(total / size) if total > 0 else 1
    
    # Ensure page is within bounds
    if page < 1: page = 1
    
    offset = (page - 1) * size
    
    # Sort and slice
    # Use the model's field dynamically
    field = getattr(model, cursor_field, model.id)
    paginated_query = query.order_by(field.desc()).offset(offset).limit(size)
    
    items = paginated_query.all()
    
    # Generate links
    def get_url(p):
        if p < 1 or p > total_pages:
            return None
        # Copy current args and update page
        args = request.args.to_dict()
        args['page'] = p
        args['size'] = size
        return url_for(request.endpoint, **args, _external=True)

    # Next cursor (if items exist)
    next_cursor = None
    if items:
        last_item = items[-1]
        cursor_val = getattr(last_item, cursor_field, None)
        if cursor_val:
            # Format if it's a datetime
            if hasattr(cursor_val, 'isoformat'):
                next_cursor = cursor_val.isoformat()
            else:
                next_cursor = str(cursor_val)

    return {
        "items": items,
        "meta": {
            "page": page,
            "size": size,
            "total": total,
            "total_pages": total_pages,
            "next_cursor": next_cursor
        },
        "links": {
            "self": get_url(page),
            "next": get_url(page + 1) if page < total_pages else None,
            "prev": get_url(page - 1) if page > 1 else None,
            "first": get_url(1),
            "last": get_url(total_pages)
        }
    }
