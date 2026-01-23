#//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////
EXPLANATION = """\
<div class="app-sidebar">
<p><em>Compare different queue indicators.</em><p>

<p>Select number of incoume and servised qequests per interval, and use the slider
to sub-select a number of pararllel  POS (servising resources) and max avaliable queue length.</p>

<p>Idea copied from the Queuing theory with Kolmogorov system of differential equations. </p>
</div>
"""

'''
HTML("""\
<style>
.app-subtitle {
    font-size: 1.5em;
}

.app-subtitle a {
    color: #106ba3;
}

.app-subtitle a:hover {
    text-decoration: underline;
}

.app-sidebar p {
    margin-bottom: 1em;
    line-height: 1.7;
}

.app-sidebar a {
    color: #106ba3;
}

.app-sidebar a:hover {
    text-decoration: underline;
}
</style>
""")
'''
#//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////
import pandas as pd
import matplotlib.pyplot as plt
import ipywidgets as widgets
from IPython.display import HTML

plt.ioff();

## Application
class App:
    
    def __init__(self, df):
        self._df = df
        available_indicators = self._df['Indicator Name'].unique()
        self._x_dropdown = self._create_indicator_dropdown(available_indicators, 0)
        self._y_dropdown = self._create_indicator_dropdown(available_indicators, 1)
        self._lambda, lambda_box = self._create_editbar(3, 'Income reaquests per interval')
        self._mu, mu_box = self._create_editbar(1, 'Serviced requests per interval')
        
        self._plot_container = widgets.Output()
        self._queue_slider, queue_slider_box = self._create_slider(0, 20, 'Max queue: ',4, '500px')
        self._POS_slider, POS_slider_box = self._create_slider(1, 10, 'POS quantity: ',3, '490px')
        self._text_result, result_box = self._create_textarea('Results')
        
        _app_container = widgets.VBox([
            widgets.VBox([lambda_box, mu_box]),
            self._plot_container,
            queue_slider_box,
            POS_slider_box,
            result_box            
        ], layout=widgets.Layout(align_items='flex-start', flex='3 0 auto', width= '700px'))
        
        self.container = widgets.VBox([
            widgets.HTML(
                (
                    '<h1>Queue estimator</h1>'
                )
                #, layout=widgets.Layout(margin='0 0 5em 0')
            ),
            widgets.HBox([
                 _app_container, 
                widgets.HTML(EXPLANATION, layout=widgets.Layout(margin='0 0 0 2em'))
            ])
        ]#, layout=widgets.Layout(flex='1 1 auto', margin='0 auto 0 auto', max_width='1024px'))
        , layout=widgets.Layout(flex='1 1 auto',  height='700px',max_width='1024px'))
        #self._update_app()
        
    @classmethod
    def from_url(cls, url):
        #df = pd.read_csv(url)
        df = pd.DataFrame({'Indicator Name':['1', '2', '1'], 'Year':[2020, 2021, 2022], 'Value':[1,2,3]})
        return cls(df)
 
    def _create_indicator_dropdown(self, indicators, initial_index):
        dropdown = widgets.Dropdown(options=indicators, value=indicators[initial_index])
        dropdown.observe(self._on_change, names=['value'])
        return dropdown   
    
    def _create_editbar(self,  initial_val, _label):
        eb_label = widgets.Label(_label)
        eb = widgets.BoundedFloatText(value=initial_val,  max=10000000)
        eb_box = widgets.HBox([eb_label, eb])
        #eb.observe(self._on_change, names=['value'])
        return eb, eb_box   
    
    def _create_slider(self, min_q, max_q, _SliderName, _InitVal, _width):
        queue_slider_label = widgets.Label(_SliderName)
        queue_slider = widgets.IntSlider(value=_InitVal,
            min=min_q, max=max_q,
            layout=widgets.Layout(width= _width)
        )
        queue_slider.observe(self._on_change, names=['value'])
        queue_slider_box = widgets.HBox([queue_slider_label, queue_slider])
        return queue_slider, queue_slider_box
    
    def _create_textarea(self, _text):
        result_label = widgets.Label('Outcome statistic:')
        result_text = widgets.Textarea(
                            value=_text,
                            #placeholder='Type something',
                            #description='Outcome statistic: ',
                            disabled=False,
                            layout  = widgets.Layout(width='550px', height='300px')
                            #width='700px',
                            #height ='700px',
                            #max_width='1024px'
                           )  
        result_box = widgets.HBox([result_label, result_text], height ='700px',width='1000px')
        return result_text, result_box
    
    def _create_plot(self, x_indicator, y_indicator, year_range):
        df = self._df[self._df['Year'].between(*year_range)]
        xs = df[df['Indicator Name'] == x_indicator]['Value']
        ys = df[df['Indicator Name'] == y_indicator]['Value']
        plt.figure(figsize=(10, 8))
        plt.xlabel(x_indicator, size=16)
        plt.ylabel(y_indicator, size=16)
        plt.gca().tick_params(axis='both', which='major', labelsize=16)
        plt.plot(xs, ys, 'o', alpha=0.3)
        
    def _on_change(self, _):
        self._update_app()
        
    def _update_app(self):
        x_indicator = self._x_dropdown.value
        y_indicator = self._y_dropdown.value
        _lambda = self._lambda.value
        _mu =  self._mu.value
        _queue = self._queue_slider.value
        _POS = self._POS_slider.value
        self._text_result.value = ResultStrPrepare(DefineOueue(_lambda, _mu, _queue, _POS))                    
        self._plot_container.clear_output(wait=True)
        #with self._plot_container:
         #   self._create_plot(x_indicator, y_indicator, queue_range)
          #  plt.show()

#//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////
if __name__ == "__main__":
    app = App.from_url('')
    app.container
    # port = 5004
    # app = demo.launch(
    #     server_name="0.0.0.0",
    #     server_port=port,
    #     show_error=False
    # )

#//////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////