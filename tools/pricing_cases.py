"""The 37 pricing regression scenarios, using fictional products and local HTML."""
from dom_helpers import tree

def build_cases(read):
    regular=read('tests/fixtures/regular-price.html'); clear=read('tests/fixtures/clearance-price.html')
    title=read('tests/fixtures/title.html'); part=read('tests/fixtures/part-number.html')
    box=lambda s:'<div data-testid="price-box" class="css-1qa1a31">'+s+'</div>'
    card=lambda s:'<div data-testid="dog-ear">'+title+part+s+'</div>'
    row=lambda reg,clear:{'title':'Example Liftgate Support','part_number':'DEMO123',
        'price_regular_raw':reg,'price_clearance_raw':clear,'price_effective_raw':clear or reg}
    cases=[]
    def add(name,html,reg=None,clearance=None,*,expected=None,provenance='Synthetic fixture arrangement; not real product or pricing data.'):
        cases.append({'name':name,'tree':tree(html),'provenance':provenance,'expected':expected if expected is not None else [row(reg,clearance)]})
    add('synthetic_regular_card',read('tests/fixtures/product-card.html'),'$42.99',provenance='Synthetic regular-only product card.')
    add('clearance_only',card(box(clear)),clearance='$15.95')
    for first,second,label in [(regular,clear,'regular_first'),(clear,regular,'clearance_first')]:
        add('shared_box_'+label,card(box(first+second)),'$42.99','$15.95')
        add('separate_boxes_'+label,card(box(first)+box(second)),'$42.99','$15.95')
    unlabeled_clear=clear.replace('<span class="css-vurnku">Clearance&nbsp;</span>','')
    labeled_wrapper='<section><span>Clearance</span>'+unlabeled_clear+'</section>'
    add('sibling_label_within_own_wrapper',card(box(regular+labeled_wrapper)),'$42.99','$15.95')
    add('sibling_label_wrapper_before_regular',card(box(labeled_wrapper+regular)),'$42.99','$15.95')
    add('single_box_sibling_clearance_label',card(box('<span>Clearance</span>'+unlabeled_clear)),clearance='$15.95')
    add('equal_regular_and_clearance_amounts',card(box(regular+clear.replace('15.95','42.99').replace('>15<','>42<').replace('>.95<','>.99<'))),'$42.99','$42.99')
    add('aria_only_regular',card(box('<div class="css-iib095" aria-label="42.99"></div>')),'$42.99')
    add('aria_only_clearance',card(box('<span>Clearance</span><div class="css-iib095" aria-label="15.95"></div>')),clearance='$15.95')
    add('split_text_without_aria',card(box(regular.replace(' aria-label="42.99"',''))),'$42.99')
    add('fallback_single_regular_box',card(box('<span>$</span><span>42</span><span>.99</span>')),'$42.99')
    add('fallback_single_clearance_box',card(box('<span>Clearance</span><span>$</span><span>15</span><span>.95</span>')),clearance='$15.95')
    add('no_price_box_no_delivery_fee_fallback',card('<p>Delivery $8.99</p>'))
    add('missing_amount_in_price_box',card(box('<span>Clearance</span>')+'<p>Delivery $8.99</p>'))
    add('hidden_regular_node',card(box(regular.replace('class="css-iib095"','class="css-iib095" style="display:none"')+clear)),clearance='$15.95')
    add('hidden_clearance_ancestor',card(box(regular+'<section style="display:none">'+clear+'</section>')),'$42.99')
    add('hidden_clearance_visibility',card(box(regular+clear.replace('class="css-iib095"','class="css-iib095" style="visibility:hidden"'))),'$42.99')
    add('multiple_cards_independent',card(box(clear))+card(box(regular)),expected=[row(None,'$15.95'),row('$42.99',None)])
    add('unassociated_shared_clearance_label',card(box('<span>Clearance</span>'+regular+unlabeled_clear)))
    add('regular_node_without_price_box',card(regular),'$42.99')
    add('clearance_node_without_price_box',card(clear),clearance='$15.95')
    add('unrelated_card_clearance_text',card(box(regular)+'<p>Other clearance products available</p>'),'$42.99')
    add('hidden_sibling_clearance_label',card(box('<span style="display:none">Clearance</span>'+regular)),'$42.99')
    add('visibility_hidden_sibling_clearance_label',card(box('<span style="visibility:hidden">Clearance</span>'+regular)),'$42.99')
    add('hidden_attribute_clearance_label',card(box('<span hidden>Clearance</span>'+regular)),'$42.99')
    add('nested_strict_wrapper',card(box('<div class="css-iib095">'+regular+clear+'</div>')),'$42.99','$15.95')
    add('same_regular_duplicates',card(box(regular+regular)),'$42.99')
    add('conflicting_regular_amounts',card(box(regular+regular.replace('42.99','43.99').replace('>42<','>43<'))))
    add('conflicting_clearance_amounts',card(box(clear+clear.replace('15.95','16.95').replace('>15<','>16<'))))
    add('multiple_fallback_tokens_ambiguous',card(box('Clearance $15.95; shipping $8.99')))
    add('detached_label_with_shipping_amount',card(box('<span>Clearance</span>'+unlabeled_clear+'<span>Shipping $8.99</span>')))
    formatted='<div class="css-iib095">$1,234.50</div>'
    unformatted='<div class="css-iib095">$1234.50</div>'
    add('equivalent_regular_formatting',card(box(formatted+unformatted)),'$1,234.50')
    add('equivalent_regular_formatting_reverse',card(box(unformatted+formatted)),'$1234.50')
    add('equivalent_clearance_leading_zeroes',card(box('<div class="css-iib095">Clearance $0015.95</div><div class="css-iib095">Clearance $15.95</div>')),clearance='$0015.95')
    return cases
