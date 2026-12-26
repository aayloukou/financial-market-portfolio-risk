library(shiny)
r <- jsonlite::read_json('results.json',simplifyVector=TRUE)
g <- read.csv('frontier.csv')
ui <- fluidPage(tags$style('body{max-width:1080px;margin:auto;color:#0b1640} h2{color:#2541b2}'),
 h2('Risque de change • Axel Loukou'),
 sidebarLayout(sidebarPanel(
 numericInput('capital','Exposition en euros',10000,min=0),
 sliderInput('idx','Frontière de Markowitz • 1 = variance minimale',1,41,1),
 selectInput('currency','Devise sous choc',c('Toutes',r$assets)),
 sliderInput('shock','Variation de la valeur en euros (%)',-30,30,-10),
 p('Choc instantané hypothétique, sans intérêts ni frais.')),
 mainPanel(h3(textOutput('impact')),textOutput('ref'),plotOutput('graph'),tableOutput('weights'),
 p('Frontière calculée sur les 504 dernières variations de 2025 et 2024. Les rendements historiques ne préjugent pas des rendements futurs.'))))
server <- function(input,output,session){
 w <- reactive(as.numeric(g[input$idx,3:8]))
 loss <- reactive({
  req(input$capital>=0)
  input$capital*input$shock/100*if(input$currency=='Toutes')1 else w()[match(input$currency,r$assets)]
 })
 output$impact <- renderText(sprintf('Variation simulée : %.2f €',loss()))
 output$ref <- renderText(sprintf('À poids égaux : %.2f €',input$capital*input$shock/100/if(input$currency=='Toutes')1 else 6))
 output$weights <- renderTable(data.frame(Devise=r$assets,Pourcentage=100*w()))
 output$graph <- renderPlot({
  plot(g$vol*100,g$ret*100,type='l',lwd=3,col='#2541b2',xlab='Volatilité annualisée (%)',ylab='Rendement moyen annualisé (%)')
  points(g$vol[input$idx]*100,g$ret[input$idx]*100,pch=19,cex=2,col='#008862')
 })
}
shinyApp(ui,server)
